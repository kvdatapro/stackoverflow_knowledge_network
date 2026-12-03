import os
import argparse
from src.data_collection import run_collection
from src.blooms_classifier import classify_questions, get_blooms_distribution
from src.network_builder import (
    build_interactions,
    build_user_network,
    filter_network_by_activity,
    get_network_summary
)
from src.network_analysis import compute_centralities, interpret_metrics, export_metrics
from src.visualization import plot_overall_network, plot_blooms_subnetworks

def main():
    parser = argparse.ArgumentParser(description="StackOverflow Knowledge Network Pipeline")
    parser.add_argument("--tag", type=str, default="python", help="StackOverflow tag to analyze")
    parser.add_argument("--offline", action="store_true", help="Run offline using existing raw CSV dataset")
    parser.add_argument("--target-nodes", type=int, default=20, help="Target nodes for filtered subgraph")
    args = parser.parse_args()

    print("=" * 60)
    print(" STACKOVERFLOW KNOWLEDGE NETWORK PIPELINE")
    print("=" * 60)

    # 1. Data Collection
    print(f"\n[1/5] Extracting Data for Tag: '{args.tag}'...")
    q_df, a_df, u_df = run_collection(tag=args.tag, offline=args.offline)
    print(f"Loaded: {len(q_df)} questions, {len(a_df)} answers, {len(u_df)} users.")

    # 2. Bloom's Taxonomy Classification
    print("\n[2/5] Categorizing Questions with Bloom's Taxonomy...")
    q_classified = classify_questions(q_df)
    os.makedirs("data/processed", exist_ok=True)
    q_classified.to_csv("data/processed/questions_classified.csv", index=False)

    dist = get_blooms_distribution(q_classified)
    print("Bloom's Taxonomy Distribution (all 6 levels):")
    for level, count in dist.items():
        pct = (count / len(q_classified) * 100) if len(q_classified) > 0 else 0
        print(f"  - {level:14s}: {count:2d} ({pct:5.1f}%)")

    # 3. Network Construction
    print("\n[3/5] Building Directed User Interaction Network...")
    interactions_df = build_interactions(q_classified, a_df)
    interactions_df.to_csv("data/processed/interactions.csv", index=False)

    full_graph = build_user_network(interactions_df, u_df)
    full_sum = get_network_summary(full_graph)
    print(f"Full Interaction Graph: {full_sum['total_nodes']} nodes, "
          f"{full_sum['unique_directed_pairs']} unique directed pairs, "
          f"{full_sum['total_answers_exchanged']} total answers exchanged.")

    # Filtering by Total Activity (Questions Asked + Answers Given)
    filtered_graph = filter_network_by_activity(full_graph, q_classified, a_df, target_nodes=args.target_nodes)
    filt_sum = get_network_summary(filtered_graph)
    print(f"Filtered Subgraph (Activity-Based): {filt_sum['total_nodes']} nodes, "
          f"{filt_sum['unique_directed_pairs']} unique directed pairs, "
          f"{filt_sum['total_answers_exchanged']} answers exchanged, "
          f"{filt_sum['isolated_nodes']} isolated nodes.")

    # 4. Network Analysis
    print("\n[4/5] Calculating Centralities and HITS...")
    metrics_df = compute_centralities(filtered_graph)
    export_metrics(metrics_df, "data/processed/network_metrics.csv")
    print(interpret_metrics(metrics_df))

    # 5. Visualizations
    print("[5/5] Generating Visualizations...")
    plot_overall_network(filtered_graph, "visualizations/overall_network.png")
    plot_blooms_subnetworks(filtered_graph, "visualizations/blooms_taxonomy_networks.png")

    print("\nPipeline complete! Outputs saved in data/ and visualizations/")

if __name__ == "__main__":
    main()
