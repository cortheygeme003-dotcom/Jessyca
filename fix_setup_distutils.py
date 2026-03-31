import sys

def replace_in_file(filepath, search, replace):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    if search in content:
        content = content.replace(search, replace)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print("Replaced successfully.")
    else:
        print("Search string not found.")

search = """import sys
import os

try:
    from setuptools import setup, Extension
except ImportError:
    from distutils.core import setup, Extension"""

replace = """import sys
import os

from setuptools import setup, Extension"""

replace_in_file("proyecto assistente local/pyaudio/setup.py", search, replace)
