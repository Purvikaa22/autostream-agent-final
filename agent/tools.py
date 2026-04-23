from typing import Dict, Any

def mock_lead_capture(name: str, email: str, platform: str) -> Dict[str, Any]:
    """
    Mock API call to capture a qualified lead.
    In production, this would POST to a CRM or database.
    """
    print(f"\n{'='*50}")
    print("🎯 LEAD CAPTURED SUCCESSFULLY!")
    print(f"   Name: {name}")
    print(f"   Email: {email}")
    print(f"   Platform: {platform}")
    print(f"{'='*50}\n")
    
    return {
        "success": True,
        "lead_id": f"LEAD-{hash(email) % 10000:04d}",
        "message": f"Lead {name} captured successfully"
    }


def validate_email(email: str) -> bool:
    """Basic email validation."""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_platform(platform: str) -> bool:
    """Check if platform is supported."""
    valid_platforms = ["youtube", "instagram", "tiktok", "twitter", "x", "linkedin"]
    return platform.lower() in valid_platforms
