"""Test script to verify OpenAI integration is working."""
import os
from dotenv import load_dotenv

load_dotenv()

print("Testing OpenAI configuration...")
print(f"AI_BACKEND: {os.getenv('AI_BACKEND')}")
print(f"OPENAI_MODEL: {os.getenv('OPENAI_MODEL')}")
print(f"OPENAI_API_KEY: {'SET' if os.getenv('OPENAI_API_KEY') else 'NOT SET'}")

print("\nTrying to import openai...")
try:
    from openai import OpenAI
    print("✓ openai package installed")
except ImportError as e:
    print(f"✗ openai package NOT installed: {e}")
    print("Run: pip install openai")
    exit(1)

print("\nTrying to create OpenAI client...")
try:
    from ai.openai_client import OpenAIParser
    parser = OpenAIParser()
    print(f"✓ OpenAI parser created with model: {parser.model}")
except Exception as e:
    print(f"✗ Failed to create parser: {e}")
    exit(1)

print("\nTesting a simple query...")
try:
    result = parser.parse("what is chrome.exe for?")
    print(f"✓ Query successful!")
    print(f"Result: {result}")
except Exception as e:
    print(f"✗ Query failed: {e}")
    exit(1)

print("\n✓ All tests passed! OpenAI integration is working.")
