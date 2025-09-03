import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run(cmd: list[str], cwd: Path, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, check=check)


def test_hellow_value_and_display_integration():
    # Translate HELLOW and run the generated Java, assert expected output
    samples = PROJECT_ROOT / "samples" / "cobol" / "HELLOW.cob"
    assert samples.exists(), f"Missing sample: {samples}"

    tr = run(["janus", "translate", str(samples)], cwd=PROJECT_ROOT)
    assert tr.returncode == 0, f"translate failed: {tr.stderr}\n{tr.stdout}"

    rr = run(["janus", "run-java"], cwd=PROJECT_ROOT)
    assert rr.returncode == 0, f"run-java failed: {rr.stderr}\n{rr.stdout}"
    # Expect exact line
    assert "HELLO, WORLD!" in rr.stdout, rr.stdout

    # Also verify Java field initializer was emitted
    gen = PROJECT_ROOT / "output" / "java" / "src" / "main" / "java" / "com" / "janus" / "generated" / "Hellow.java"
    assert gen.exists(), f"Missing generated Hellow.java at {gen}"
    txt = gen.read_text(encoding="utf-8")
    # Normalize spaces in source before comparison so formatting differences don't fail the test
    assert "publicStringwsName=\"WORLD\";" in txt.replace(" ", ""), "VALUE clause not initialized in Hellow.java"


def test_customer_group_occurs_mapping():
    samples = PROJECT_ROOT / "samples" / "cobol" / "CUSTOMER.cob"
    assert samples.exists(), f"Missing sample: {samples}"

    tr = run(["janus", "translate", str(samples)], cwd=PROJECT_ROOT)
    assert tr.returncode == 0, f"translate failed: {tr.stderr}\n{tr.stdout}"

    gen = PROJECT_ROOT / "output" / "java" / "src" / "main" / "java" / "com" / "janus" / "generated" / "Customer.java"
    assert gen.exists(), f"Missing generated Customer.java at {gen}"
    txt = gen.read_text(encoding="utf-8")

    # Expect an inner class for CUSTOMER-REC with children fields and a List field in the outer class
    assert "class CustomerRec" in txt, "Expected inner class for CUSTOMER-REC"
    # Outer field as List<CustomerRec>
    assert "List<CustomerRec> customerRec" in txt.replace("  ", " "), "Expected List<CustomerRec> field on outer class"

    # Child fields exist inside inner class (names camelCased); tolerate formatting/import differences
    t = txt.replace(" ", "")
    assert "publicStringcustomerName" in t
    assert (
        "publicLongcustomerId" in t
        or "publicIntegercustomerId" in t
        or "publicBigIntegercustomerId" in t
    )
    assert "publicBigDecimalbalance" in t
