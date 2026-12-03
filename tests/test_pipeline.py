import unittest
import pandas as pd
import networkx as nx

from src.blooms_classifier import classify_text, classify_questions
from src.network_builder import (
    build_interactions,
    build_user_network,
    filter_network_by_activity,
    get_network_summary
)
from src.network_analysis import compute_centralities
from tests.mock_data import generate_mock_datasets

class TestStackOverflowNetworkPipeline(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.q_df, cls.a_df, cls.u_df = generate_mock_datasets("tests/test_data")
        cls.classified_q = classify_questions(cls.q_df)

    def test_01_blooms_classification_keywords(self):
        """Test Bloom's classification on specific ACM computing keywords across all levels."""
        self.assertEqual(classify_text("recall syntax for dictionary"), "Remembering")
        self.assertEqual(classify_text("explain concept of GIL in Python"), "Understanding")
        self.assertEqual(classify_text("implement binary search algorithm"), "Applying")
        self.assertEqual(classify_text("debug race condition in thread pool"), "Analyzing")
        self.assertEqual(classify_text("critique performance trade-off"), "Evaluating")
        self.assertEqual(classify_text("architect microservices backend"), "Creating")

    def test_02_edge_direction_answerer_to_asker(self):
        """Verify edge direction is strictly Answerer -> Asker."""
        interactions = build_interactions(self.classified_q, self.a_df)
        G = build_user_network(interactions, self.u_df)

        self.assertTrue(G.has_edge(2, 1), "Edge from Answerer (2) to Asker (1) must exist")
        self.assertFalse(G.has_edge(1, 2), "Reverse edge (1 -> 2) should not exist")

    def test_03_edge_weight_accumulation(self):
        """Verify multiple answers between same user pair accumulate into edge weight."""
        interactions = build_interactions(self.classified_q, self.a_df)
        G = build_user_network(interactions, self.u_df)

        self.assertEqual(G[2][1]["weight"], 3)
        self.assertIn("Applying", G[2][1]["blooms"])
        self.assertIn("Remembering", G[2][1]["blooms"])

    def test_04_known_centrality_values(self):
        """Verify in-degree and out-degree centralities match exact graph topology calculations."""
        test_G = nx.DiGraph()
        test_G.add_node(1, display_name="Alice")
        test_G.add_node(2, display_name="Bob")
        test_G.add_node(3, display_name="Charlie")
        test_G.add_edge(2, 1, weight=1)
        test_G.add_edge(3, 1, weight=1)

        metrics = compute_centralities(test_G)
        alice_metrics = metrics[metrics["user_id"] == 1].iloc[0]
        bob_metrics = metrics[metrics["user_id"] == 2].iloc[0]

        self.assertAlmostEqual(alice_metrics["in_degree"], 1.0, places=3)
        self.assertAlmostEqual(alice_metrics["out_degree"], 0.0, places=3)
        self.assertAlmostEqual(bob_metrics["in_degree"], 0.0, places=3)
        self.assertAlmostEqual(bob_metrics["out_degree"], 0.5, places=3)

    def test_05_empty_dataset_handling(self):
        """Verify pipeline handles completely empty DataFrames without crashing."""
        empty_q = pd.DataFrame()
        empty_a = pd.DataFrame()
        interactions = build_interactions(empty_q, empty_a)
        self.assertTrue(interactions.empty)

        G = build_user_network(interactions)
        self.assertEqual(G.number_of_nodes(), 0)
        self.assertEqual(G.number_of_edges(), 0)

        metrics = compute_centralities(G)
        self.assertTrue(metrics.empty)

    def test_06_missing_user_ids(self):
        """Verify interactions drop rows where user IDs are missing or NaN."""
        q_nan = pd.DataFrame([
            {"question_id": 999, "owner_user_id": None, "owner_display_name": "Ghost", "blooms_level": "Applying"}
        ])
        a_valid = pd.DataFrame([
            {"answer_id": 888, "question_id": 999, "owner_user_id": 5, "owner_display_name": "Eve"}
        ])
        interactions = build_interactions(q_nan, a_valid)
        self.assertEqual(len(interactions), 0, "Interactions with missing asker ID must be dropped")

    def test_07_duplicate_records_handling(self):
        """Verify duplicate answer records are de-duplicated."""
        q_df = pd.DataFrame([
            {"question_id": 501, "owner_user_id": 10, "owner_display_name": "User10", "blooms_level": "Applying"}
        ])
        a_df = pd.DataFrame([
            {"answer_id": 601, "question_id": 501, "owner_user_id": 20, "owner_display_name": "User20"},
            {"answer_id": 601, "question_id": 501, "owner_user_id": 20, "owner_display_name": "User20"}
        ])
        interactions = build_interactions(q_df, a_df)
        self.assertEqual(len(interactions), 1, "Duplicate answer_id must be de-duplicated to 1 interaction")

    def test_08_questions_without_answers(self):
        """Verify questions with zero answers (e.g. Q105) do not produce orphaned interactions."""
        interactions = build_interactions(self.classified_q, self.a_df)
        self.assertNotIn(105, interactions["question_id"].values)

    def test_09_activity_filtering(self):
        """Verify filter_network_by_activity ranks nodes by questions + answers correctly."""
        interactions = build_interactions(self.classified_q, self.a_df)
        full_G = build_user_network(interactions, self.u_df)

        filtered_G = filter_network_by_activity(full_G, self.q_df, self.a_df, target_nodes=2)
        self.assertEqual(filtered_G.number_of_nodes(), 2)
        self.assertIn(2, filtered_G.nodes())

if __name__ == "__main__":
    unittest.main()
