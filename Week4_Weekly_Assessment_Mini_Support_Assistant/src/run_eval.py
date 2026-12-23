from .task1_classifier import run_eval
import json

if __name__ == "__main__":
    for version in ("v1","v2"):
        report=run_eval(version)
        print(f"{version}: {report['correct']}/{report['total']} = {report['accuracy']:.1%} | mode={','.join(report['mode'])}")
    print("Detailed reports saved in outputs/eval_v1.json and outputs/eval_v2.json")
