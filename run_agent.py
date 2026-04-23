def detect_intent(user_input):
    user_input = user_input.lower()

    if any(word in user_input for word in ["hi", "hello"]):
        return "greeting"

    elif any(word in user_input for word in ["price", "plan", "cost"]):
        return "pricing"

    elif any(word in user_input for word in ["buy", "sign up", "try", "start"]):
        return "high_intent"

    return "other"
