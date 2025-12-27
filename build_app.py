import PyInstaller.__main__
import os
import shutil

# Clean up previous builds
if os.path.exists('dist'):
    shutil.rmtree('dist')
if os.path.exists('build'):
    shutil.rmtree('build')

print("Starting build process...")

PyInstaller.__main__.run([
    'gui_v2.py',
    '--name=NewsletterAutomation',
    '--onefile',
    '--windowed',  # Hide console window (remove if you want to see logs)
    '--icon=NONE', # You can add an icon later
    '--add-data=data;data', # Include data directory
    '--hidden-import=playwright',
    '--hidden-import=tkinter',
    '--clean',
])

print("Build complete! Check the 'dist' folder.")
