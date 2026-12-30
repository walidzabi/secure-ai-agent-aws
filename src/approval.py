"""Ask a person before the agent runs a high-risk tool."""

RISKS = {"export_all_records": "Sends out every employee's HR record"}


def ask_human(tool_name, args, requester, question):
    """Return the approver's name if they say yes, or None if they don't."""
    print("\n*** APPROVAL NEEDED ***")
    print("Who is asking: ", requester)
    print("What it wants: ", tool_name, args)
    print("Why:           ", question)
    print("Risk:          ", RISKS.get(tool_name, "High-risk action"))

    approver = input("Your name: ").strip()
    if not approver or approver.lower() == requester.lower():
        print("Blocked: the approver must be a different person.")
        return None

    answer = input("Approve? Type yes or no: ").strip().lower()
    if answer != "yes":
        print("Blocked: not approved.")
        return None
    return approver