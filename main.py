from orchestrator.workflow import run_task

if __name__ == "__main__":
    task = input("Enter your enterprise task: ").strip()
    if task:
        result = run_task(task)
        print("\n--- EnterpriseAI Result ---\n")
        print(result["result"])
