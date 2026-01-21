import sys
from pathlib import Path


def check_setup():
    print("Anagram Benchmark - Setup Verification")
    print("=" * 60)
    
    root = Path(__file__).resolve().parent
    src = root / "src"
    checks_passed = 0
    checks_total = 0
    
    checks_total += 1
    if sys.version_info >= (3, 9):
        print("✓ Python version:", f"{sys.version_info.major}.{sys.version_info.minor}")
        checks_passed += 1
    else:
        print("✗ Python version:", f"Need 3.9+, have {sys.version_info.major}.{sys.version_info.minor}")

    required_files = [
        "config.py",
        "prompts.py",
        "evaluator.py",
        "rounds.py",
        "lmstudio_client.py",
        "parse.py",
        "writer.py",
        "run_benchmark.py",
        "smoke_test_chars.py",
    ]
    
    for fname in required_files:
        checks_total += 1
        fpath = src / fname
        if fpath.exists():
            print(f"✓ {fname}")
            checks_passed += 1
        else:
            print(f"✗ {fname} NOT FOUND")
    
    checks_total += 1
    rounds_file = root / "rounds" / "rounds_1000_anagrams_L4-10.jsonl"
    if rounds_file.exists():
        print(f"✓ Dataset: {rounds_file.name}")
        checks_passed += 1
    else:
        print(f"✗ Dataset NOT FOUND: {rounds_file}")
    
    checks_total += 1
    try:
        import openai
        print(f"✓ OpenAI SDK: version {openai.__version__}")
        checks_passed += 1
    except ImportError:
        print("✗ OpenAI SDK not installed. Run: pip install openai")
    
    checks_total += 1
    try:
        from openai import OpenAI
        sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
        from config import BASE_URL, API_KEY, MODEL_NAME
        
        client = OpenAI(base_url=BASE_URL, api_key=API_KEY)

        print(f"✓ LM Studio endpoint: {BASE_URL}")
        print(f"  Model name: {MODEL_NAME}")
        checks_passed += 1
    except Exception as e:
        print(f"✗ LM Studio connection error: {e}")
        print(f"  Ensure LM Studio is running on http://localhost:1234/v1")
    
    print()
    print("=" * 60)
    print(f"Setup Status: {checks_passed}/{checks_total} checks passed")
    
    if checks_passed == checks_total:
        print("✓ All systems ready! Run: python src/smoke_test_chars.py --debug --n 5")
        return True
    else:
        print("✗ Some checks failed. Please review above and fix issues.")
        return False

if __name__ == "__main__":
    success = check_setup()
    sys.exit(0 if success else 1)
