import os
import pandas as pd

def generate_mock_datasets(output_dir="tests/test_data"):
    os.makedirs(output_dir, exist_ok=True)

    questions_data = [
        {"question_id": 101, "title": "How to recall variable in Python?", "body": "Need to recall state",
         "owner_user_id": 1, "owner_display_name": "Alice", "score": 3, "view_count": 50, "answer_count": 2,
         "tags": "python", "creation_date": 1600000000},
        {"question_id": 102, "title": "Explain generator concepts", "body": "Please explain how yield works",
         "owner_user_id": 2, "owner_display_name": "Bob", "score": 5, "view_count": 120, "answer_count": 1,
         "tags": "python", "creation_date": 1600001000},
        {"question_id": 103, "title": "Implement quicksort algorithm", "body": "Write quicksort in python",
         "owner_user_id": 1, "owner_display_name": "Alice", "score": 8, "view_count": 200, "answer_count": 2,
         "tags": "python", "creation_date": 1600002000},
        {"question_id": 104, "title": "Debug memory leak in asyncio", "body": "Troubleshoot coroutine leak",
         "owner_user_id": 3, "owner_display_name": "Charlie", "score": 4, "view_count": 80, "answer_count": 1,
         "tags": "python;asyncio", "creation_date": 1600003000},
        {"question_id": 105, "title": "Question without answers", "body": "Unanswered question test",
         "owner_user_id": 4, "owner_display_name": "David", "score": 1, "view_count": 10, "answer_count": 0,
         "tags": "python", "creation_date": 1600004000}
    ]

    answers_data = [
        {"answer_id": 201, "question_id": 101, "owner_user_id": 2, "owner_display_name": "Bob",
         "score": 4, "is_accepted": True, "creation_date": 1600000500},
        {"answer_id": 202, "question_id": 101, "owner_user_id": 3, "owner_display_name": "Charlie",
         "score": 2, "is_accepted": False, "creation_date": 1600000600},
        {"answer_id": 203, "question_id": 102, "owner_user_id": 3, "owner_display_name": "Charlie",
         "score": 5, "is_accepted": True, "creation_date": 1600001500},
        {"answer_id": 204, "question_id": 103, "owner_user_id": 2, "owner_display_name": "Bob",
         "score": 6, "is_accepted": True, "creation_date": 1600002500},
        {"answer_id": 205, "question_id": 103, "owner_user_id": 2, "owner_display_name": "Bob",
         "score": 1, "is_accepted": False, "creation_date": 1600002600},
        {"answer_id": 206, "question_id": 104, "owner_user_id": 1, "owner_display_name": "Alice",
         "score": 3, "is_accepted": True, "creation_date": 1600003500}
    ]

    users_data = [
        {"user_id": 1, "display_name": "Alice", "reputation": 1500, "user_type": "registered"},
        {"user_id": 2, "display_name": "Bob", "reputation": 3200, "user_type": "registered"},
        {"user_id": 3, "display_name": "Charlie", "reputation": 800, "user_type": "registered"},
        {"user_id": 4, "display_name": "David", "reputation": 50, "user_type": "registered"}
    ]

    q_df = pd.DataFrame(questions_data)
    a_df = pd.DataFrame(answers_data)
    u_df = pd.DataFrame(users_data)

    q_df.to_csv(os.path.join(output_dir, "mock_questions.csv"), index=False)
    a_df.to_csv(os.path.join(output_dir, "mock_answers.csv"), index=False)
    u_df.to_csv(os.path.join(output_dir, "mock_users.csv"), index=False)

    return q_df, a_df, u_df
