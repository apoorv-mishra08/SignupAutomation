"""
Intelligent form field detection using OpenAI API and heuristic-based fallback.
Identifies form fields dynamically regardless of HTML structure variations.
"""
import logging
import re
from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger("newsletter_scraper")


class FieldType(Enum):
    """Recognized form field types"""
    EMAIL = "email"
    NAME = "name"
    FIRST_NAME = "first_name"
    LAST_NAME = "last_name"
    PHONE = "phone"
    COMPANY = "company"
    COUNTRY = "country"
    SUBMIT = "submit"
    OTHER = "other"


@dataclass
class FormField:
    """Represents a detected form field"""
    field_type: FieldType
    selector: str
    confidence: float
    detection_method: str  # "ai", "heuristic"
    label: Optional[str] = None
    placeholder: Optional[str] = None


class FormDetector:
    """Detects form fields using AI and heuristics"""
    
    def __init__(self, api_key: str = None, model: str = None):
        from config import Config
        self.api_key = api_key or Config.OPENAI_API_KEY
        self.model = model or Config.OPENAI_MODEL
        self.client = None
        
        if self.api_key:
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key)
                logger.info(f"OpenAI client initialized (model: {self.model})")
            except Exception as e:
                logger.warning(f"Could not initialize OpenAI client: {e}")
    
    async def detect_fields(self, html_content: str, url: str = None) -> List[Dict]:
        """
        Main detection method - combines AI and heuristic approaches.
        Returns simplified dict format for easy use.
        """
        fields = []
        
        # Try AI detection first if available
        if self.client:
            try:
                ai_fields = await self._detect_with_ai(html_content)
                fields.extend(ai_fields)
                logger.info(f"AI detection found {len(ai_fields)} fields")
            except Exception as e:
                logger.warning(f"AI detection failed: {e}")
        
        # If AI didn't find enough, use heuristics
        if len(fields) < 1:
            heuristic_fields = self._detect_heuristic(html_content)
            
            # Merge results (deduplicate by selector)
            seen_selectors = {f.get('selector') for f in fields}
            for hf in heuristic_fields:
                if hf.get('selector') not in seen_selectors:
                    fields.append(hf)
        
        return fields
    
    async def _detect_with_ai(self, html_content: str) -> List[Dict]:
        """Detect fields using OpenAI API"""
        if not self.client:
            return []
        
        try:
            # Truncate HTML if too long
            max_html_length = 12000
            if len(html_content) > max_html_length:
                # Extract just form-related content
                form_html = self._extract_form_content(html_content)
                html_content = form_html[:max_html_length] if len(form_html) > max_html_length else form_html
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": """You are a form analyzer expert. Identify newsletter signup form fields in HTML.
Return ONLY a valid JSON array of objects with these exact fields:
- type: one of "email", "name", "first_name", "last_name", "phone", "company", "submit"
- selector: CSS selector to target the field (use #id if available, otherwise [name="value"] or .class)
- required: boolean (true/false)

Example output:
[{"type": "email", "selector": "#email", "required": true}, {"type": "submit", "selector": "button[type=submit]", "required": false}]

IMPORTANT: Return ONLY the JSON array, no explanation, no markdown formatting."""
                    },
                    {
                        "role": "user", 
                        "content": f"Find the newsletter/email signup form fields in this HTML:\n\n{html_content}"
                    }
                ],
                max_tokens=1000,
                temperature=0.1
            )
            
            response_text = response.choices[0].message.content.strip()
            
            # Parse JSON from response
            import json
            
            # Handle markdown code blocks
            if "```" in response_text:
                parts = response_text.split("```")
                for part in parts:
                    part = part.strip()
                    if part.startswith("json"):
                        part = part[4:].strip()
                    if part.startswith("["):
                        response_text = part
                        break
            
            # Clean up common issues
            response_text = response_text.strip()
            if not response_text.startswith("["):
                # Try to find JSON array in response
                start_idx = response_text.find("[")
                end_idx = response_text.rfind("]") + 1
                if start_idx != -1 and end_idx > start_idx:
                    response_text = response_text[start_idx:end_idx]
            
            fields = json.loads(response_text)
            return fields if isinstance(fields, list) else []
            
        except Exception as e:
            logger.warning(f"AI field detection error: {e}")
            return []
    
    def _extract_form_content(self, html_content: str) -> str:
        """Extract just the form-related HTML to reduce token usage"""
        # Try to find form elements
        form_pattern = r'<form[^>]*>.*?</form>'
        forms = re.findall(form_pattern, html_content, re.IGNORECASE | re.DOTALL)
        if forms:
            return "\n".join(forms)
        
        # Fallback: find areas with input elements
        input_pattern = r'.{0,500}<input[^>]*>.{0,500}'
        inputs = re.findall(input_pattern, html_content, re.IGNORECASE | re.DOTALL)
        if inputs:
            return "\n".join(inputs)
        
        return html_content
    
    def _detect_heuristic(self, html_content: str) -> List[Dict]:
        """Heuristic-based field detection - Aggressive search for ANY form fields"""
        fields = []
        seen_selectors = set()
        
        # Email field patterns (most common newsletter field)
        email_patterns = [
            (r'<input[^>]*type=["\']email["\'][^>]*>', 'email'),
            (r'<input[^>]*type=["\']text["\'][^>]*name=["\'][^"\']*email[^"\']*["\'][^>]*>', 'email'),
            (r'<input[^>]*name=["\'][^"\']*email[^"\']*["\'][^>]*type=["\']text["\'][^>]*>', 'email'),
            (r'<input[^>]*name=["\'][^"\']*mail[^"\']*["\'][^>]*>', 'email'),
            (r'<input[^>]*id=["\'][^"\']*email[^"\']*["\'][^>]*>', 'email'),
            (r'<input[^>]*placeholder=["\'][^"\']*e-?mail[^"\']*["\'][^>]*>', 'email'),
            (r'<input[^>]*aria-label=["\'][^"\']*email[^"\']*["\'][^>]*>', 'email'),
            (r'<input[^>]*data-[^>]*email[^>]*>', 'email'),
            # Fallback: any text input that might be email (when no explicit type)
            (r'<input[^>]*(?!type=)[^>]*name=["\'][^"\']*(?:user|contact|address)[^"\']*["\'][^>]*type=["\']text["\'][^>]*>', 'email'),
        ]
        
        # Name field patterns
        name_patterns = [
            (r'<input[^>]*name=["\']name["\'][^>]*>', 'name'),
            (r'<input[^>]*id=["\']name["\'][^>]*>', 'name'),
            (r'<input[^>]*name=["\'][^"\']*full[_-]?name[^"\']*["\'][^>]*>', 'name'),
            (r'<input[^>]*name=["\'][^"\']*fullname[^"\']*["\'][^>]*>', 'name'),
            (r'<input[^>]*name=["\'][^"\']*first[_-]?name[^"\']*["\'][^>]*>', 'first_name'),
            (r'<input[^>]*name=["\'][^"\']*last[_-]?name[^"\']*["\'][^>]*>', 'last_name'),
            (r'<input[^>]*id=["\'][^"\']*first[_-]?name[^"\']*["\'][^>]*>', 'first_name'),
            (r'<input[^>]*id=["\'][^"\']*last[_-]?name[^"\']*["\'][^>]*>', 'last_name'),
            (r'<input[^>]*placeholder=["\'][^"\']*(?:first|last|full)\s*name[^"\']*["\'][^>]*>', 'name'),
        ]
        
        # Phone patterns
        phone_patterns = [
            (r'<input[^>]*type=["\']tel["\'][^>]*>', 'phone'),
            (r'<input[^>]*name=["\'][^"\']*phone[^"\']*["\'][^>]*>', 'phone'),
            (r'<input[^>]*name=["\'][^"\']*mobile[^"\']*["\'][^>]*>', 'phone'),
            (r'<input[^>]*id=["\'][^"\']*phone[^"\']*["\'][^>]*>', 'phone'),
            (r'<input[^>]*placeholder=["\'][^"\']*phone[^"\']*["\'][^>]*>', 'phone'),
        ]
        
        # Country patterns (inputs and selects)
        country_patterns = [
            (r'<select[^>]*name=["\'][^"\']*countr[^"\']*["\'][^>]*>', 'country'),
            (r'<select[^>]*id=["\'][^"\']*countr[^"\']*["\'][^>]*>', 'country'),
            (r'<input[^>]*name=["\'][^"\']*countr[^"\']*["\'][^>]*>', 'country'),
            (r'<input[^>]*id=["\'][^"\']*countr[^"\']*["\'][^>]*>', 'country'),
        ]
        
        # Company patterns
        company_patterns = [
            (r'<input[^>]*name=["\'][^"\']*company[^"\']*["\'][^>]*>', 'company'),
            (r'<input[^>]*name=["\'][^"\']*organization[^"\']*["\'][^>]*>', 'company'),
            (r'<input[^>]*name=["\'][^"\']*org[^"\']*["\'][^>]*>', 'company'),
            (r'<input[^>]*id=["\'][^"\']*company[^"\']*["\'][^>]*>', 'company'),
        ]
        
        all_patterns = (email_patterns + name_patterns + phone_patterns + 
                       country_patterns + company_patterns)
        
        for pattern, field_type in all_patterns:
            matches = re.findall(pattern, html_content, re.IGNORECASE)
            for match in matches:
                selector = self._extract_selector(match)
                if selector and selector not in seen_selectors:
                    fields.append({
                        'type': field_type,
                        'selector': selector,
                        'required': 'required' in match.lower()
                    })
                    seen_selectors.add(selector)
        
        # Detect submit buttons - CRITICAL for form submission
        submit_selectors = []
        submit_patterns = [
            (r'<button[^>]*type=["\']submit["\'][^>]*>', 'button[type="submit"]'),
            (r'<input[^>]*type=["\']submit["\'][^>]*>', 'input[type="submit"]'),
            (r'<button[^>]*>[^<]*(?:subscribe|sign\s*up|join|submit|apply|register)[^<]*</button>', 'button:has-text("submit")'),
            (r'<a[^>]*(?:onclick|href)[^>]*>.*?(?:subscribe|sign\s*up|submit)[^<]*</a>', 'a[href*="subscribe"]'),
        ]
        
        for pattern, fallback_selector in submit_patterns:
            matches = re.findall(pattern, html_content, re.IGNORECASE)
            if matches:
                selector = self._extract_selector(matches[0])
                if not selector:
                    selector = fallback_selector
                if selector not in seen_selectors:
                    submit_selectors.append({
                        'type': 'submit',
                        'selector': selector,
                        'required': False
                    })
                    seen_selectors.add(selector)
        
        # If we found submit buttons, add them
        fields.extend(submit_selectors)
        
        # If we didn't find a submit button but found form fields, create a generic one
        if not submit_selectors and len(fields) > 0:
            logger.info("No explicit submit button found, adding generic selectors")
            generic_submit_selectors = [
                'button[type="submit"]',
                'button:has-text("Submit")',
                'input[type="submit"]',
                'a[class*="submit"]',
            ]
            for selector in generic_submit_selectors:
                if selector not in seen_selectors:
                    fields.append({
                        'type': 'submit',
                        'selector': selector,
                        'required': False
                    })
                    break
        
        logger.info(f"Heuristic detected {len(fields)} form fields")
        return fields
    
    def _extract_selector(self, input_html: str) -> Optional[str]:
        """Extract best CSS selector from input element"""
        # Try ID first (most specific)
        id_match = re.search(r'id=["\']([^"\']+)["\']', input_html, re.IGNORECASE)
        if id_match:
            return f"#{id_match.group(1)}"
        
        # Try name attribute
        name_match = re.search(r'name=["\']([^"\']+)["\']', input_html, re.IGNORECASE)
        if name_match:
            return f'[name="{name_match.group(1)}"]'
        
        # Try type + class combination
        type_match = re.search(r'type=["\']([^"\']+)["\']', input_html, re.IGNORECASE)
        class_match = re.search(r'class=["\']([^"\']+)["\']', input_html, re.IGNORECASE)
        
        if type_match:
            type_val = type_match.group(1)
            if class_match:
                first_class = class_match.group(1).split()[0]
                return f'input[type="{type_val}"].{first_class}'
            return f'input[type="{type_val}"]'
        
        if class_match:
            classes = class_match.group(1).split()
            if classes:
                return f'.{classes[0]}'
        
        return None
    
    async def detect_fields_with_ai(self, html_content: str) -> List['FormField']:
        """
        Detect form fields using AI and return FormField objects.
        Compatible with form_filler.py expectations.
        """
        if not self.client:
            return []
        
        try:
            ai_fields_dict = await self._detect_with_ai(html_content)
            
            fields = []
            for field_dict in ai_fields_dict:
                field = FormField(
                    field_type=FieldType(field_dict.get('type', 'other')),
                    selector=field_dict.get('selector', ''),
                    confidence=0.9,  # AI detection is high confidence
                    detection_method='ai',
                    label=field_dict.get('label'),
                    placeholder=field_dict.get('placeholder')
                )
                fields.append(field)
            
            logger.info(f"AI detection returned {len(fields)} FormField objects")
            return fields
        
        except Exception as e:
            logger.error(f"Error in detect_fields_with_ai: {e}")
            return []
    
    def detect_fields_heuristic(self, html_content: str) -> List['FormField']:
        """
        Detect form fields using heuristics and return FormField objects.
        Compatible with form_filler.py expectations.
        """
        try:
            heuristic_fields_dict = self._detect_heuristic(html_content)
            
            fields = []
            for field_dict in heuristic_fields_dict:
                field = FormField(
                    field_type=FieldType(field_dict.get('type', 'other')),
                    selector=field_dict.get('selector', ''),
                    confidence=0.7,  # Heuristic detection is medium confidence
                    detection_method='heuristic',
                    label=field_dict.get('label'),
                    placeholder=field_dict.get('placeholder')
                )
                fields.append(field)
            
            logger.info(f"Heuristic detection returned {len(fields)} FormField objects")
            return fields
        
        except Exception as e:
            logger.error(f"Error in detect_fields_heuristic: {e}")
            return []
