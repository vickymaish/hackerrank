import pandas as pd
import matplotlib.pyplot as plt
from colorama import Fore, Style, init
init(autoreset=True)

def load_data():
    df = pd.read_csv("../support_tickets/output.csv")
    return df


def basic_stats(df):
    print("\n--- STATUS DISTRIBUTION ---")
    print(df["Status"].value_counts())

    print("\n--- REQUEST TYPE DISTRIBUTION ---")
    print(df["Request Type"].value_counts())

    print("\n--- DOMAIN AREA ---")
    print(df["Product Area"].value_counts())


def score_analysis(df):
    df["score"] = df["Justification"].str.extract(r"([\d.]+)").astype(float)

    plt.hist(df["score"].dropna(), bins=20)
    plt.title("Retrieval Score Distribution")
    plt.xlabel("Score")
    plt.ylabel("Count")
    plt.show()


def escalation_analysis(df):
    grouped = df.groupby("Status")["Request Type"].value_counts().unstack()
    grouped.plot(kind="bar", stacked=True)

    plt.title("Escalation vs Request Type")
    plt.show()


def false_positive_view(df):
    suspicious = df[
        (df["Status"] == "escalated") &
        (df["Request Type"] == "invalid")
    ]

    print("\n--- POSSIBLE FALSE POSITIVES ---")
    print(suspicious[["Issue", "Justification"]].head(10))

def colored_escalations(df):
    print("\n--- ESCALATED CASES (COLORED VIEW) ---\n")

    escalated_df = df[df["Status"] == "escalated"]

    for _, row in escalated_df.iterrows():
        print(
            Fore.RED + "ESCALATED" + Style.RESET_ALL,
            "| Issue:", str(row["Issue"])[:80],
            "| Type:", row["Request Type"],
            "| Justification:", row["Justification"]
        )

    print("\nTotal escalated:", len(escalated_df))

def sample_responses(df):
    print("\n--- SAMPLE RESPONSES ---\n")

    for _, row in df.head(5).iterrows():
        print("ISSUE:", row["Issue"])
        print("STATUS:", row["Status"])
        print("RESPONSE:", row["Response"])
        print("-" * 50)
def main():
    df = load_data()

    basic_stats(df)
    score_analysis(df)
    escalation_analysis(df)
    false_positive_view(df)
    colored_escalations(df) 
    sample_responses(df)


if __name__ == "__main__":
    main()