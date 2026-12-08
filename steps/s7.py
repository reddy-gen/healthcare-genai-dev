from genai.agent import choose
cases = {"Show the readmission rate": "readmission", "Top cost by condition": "cost",
         "Monthly utilization": "utilization", "What is the weather?": None}
passed = 0
for question, expected in cases.items():
    got = choose(question)
    passed += got == expected
    print("PASS" if got == expected else "FAIL", question, "->", got)
print(f"Tool selection score: {passed}/{len(cases)}")
