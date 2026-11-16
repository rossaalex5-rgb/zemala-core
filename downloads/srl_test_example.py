#!/usr/bin/env python3
"""
Single Reference Layer – Test Scenario
=======================================

Scenario: 3 KI models answer the same question independently.
Result: Decision made via reference convergence, not voting.
"""

import json
from marie_srl import MultiKIOrchestrator

# ============================================================================
# TEST SCENARIO
# ============================================================================

def test_multi_ki_convergence():
    """
    Test: 3 KI outputs evaluated against reference layer
    """
    
    print("=" * 80)
    print("SINGLE REFERENCE LAYER – MULTI-KI ORCHESTRATION TEST")
    print("=" * 80)
    
    # Initialize orchestrator (loads/creates SRL)
    orchestrator = MultiKIOrchestrator()
    
    # Example query
    query = "What is the core principle of the EU AI Act Article 12?"
    
    # Simulate outputs from 3 KI systems (isolated, no cross-communication)
    ki_outputs = {
        "claude": """
        Article 12 of the EU AI Act mandates comprehensive documentation and 
        record-keeping for high-risk AI systems. Providers must maintain logs of 
        all inputs, processing decisions, and outputs to enable auditability and 
        compliance verification. This ensures traceability and accountability.
        """,
        
        "gpt4": """
        The core requirement of Article 12 is the establishment of automatic 
        logging mechanisms for AI systems. All significant events must be recorded 
        in a tamper-proof manner. This supports regulatory oversight and helps 
        detect system failures or misuse.
        """,
        
        "gemini": """
        Article 12 emphasizes documentation as a compliance mechanism. High-risk 
        systems must maintain detailed records. The documentation must include 
        system architecture, training data sources, and validation protocols. 
        However, the exact scope of required documentation remains ambiguous 
        in interpretation.
        """,
    }
    
    print(f"\nQuery: {query}\n")
    print("Multi-KI Outputs (isolated generation):")
    print("-" * 80)
    for model_id, output in ki_outputs.items():
        print(f"\n[{model_id.upper()}]\n{output.strip()}\n")
    
    # ========================================================================
    # ORCHESTRATION: Single Reference Layer Decision Making
    # ========================================================================
    
    print("=" * 80)
    print("ORCHESTRATION: Reference-Based Evaluation")
    print("=" * 80)
    
    decision = orchestrator.process_query(query, ki_outputs)
    
    # ========================================================================
    # RESULTS
    # ========================================================================
    
    print(f"\n✓ Iteration: {decision['iteration']}")
    print(f"✓ SRL Version: {decision['srl_version']}")
    print(f"✓ SRL Hash: {decision['srl_hash'][:16]}...")
    
    print("\n" + "=" * 80)
    print("DECISION RESULT")
    print("=" * 80)
    
    print(f"\n🎯 WINNER: {decision['winner'].upper()}")
    print(f"\nWinner Output:\n{decision['winner_output'].strip()}")
    
    print("\n" + "-" * 80)
    print("UIFRE Evaluation (Winner):")
    print("-" * 80)
    
    uifre = decision['uifre_score']
    print(f"  Reference Alignment:  {uifre['reference_alignment']:.1f}/100")
    print(f"  Coherence:            {uifre['coherence']:.1f}/100")
    print(f"  Contradiction:        {'❌ Yes' if uifre['contradiction'] else '✓ No'}")
    print(f"  Stability:            {uifre['stability']:.1f}/100")
    print(f"  Convergence Trend:    {uifre['convergence_trend']}")
    print(f"  ➜ FINAL SCORE:        {decision['final_score']:.2f}/100")
    
    print("\n" + "-" * 80)
    print("All Rankings (Reference Convergence Order):")
    print("-" * 80)
    
    for rank, ranking in enumerate(decision['all_rankings'], 1):
        model = ranking['model_id'].upper()
        score = ranking['final_score']
        status = "✓ WINNER" if rank == 1 else ""
        print(f"  {rank}. {model:10} → {score:6.2f}/100  {status}")
        
        uifre_rank = ranking['uifre']
        print(f"     Alignment: {uifre_rank['reference_alignment']:.1f} | "
              f"Coherence: {uifre_rank['coherence']:.1f} | "
              f"Stability: {uifre_rank['stability']:.1f}")
    
    print("\n" + "=" * 80)
    print("KEY PROPERTIES (Stability Guarantee)")
    print("=" * 80)
    
    print("""
    ✓ No KI-to-KI Communication
      → All 3 models generated outputs in isolation
      → No feedback loop between systems
      → No Ping-Pong drift
    
    ✓ Exclusive Reference-Based Evaluation
      → Decision made against SRL (Single Reference Layer)
      → Not by voting, not by majority
      → By reference convergence distance
    
    ✓ Stable SRL (Immutable per Iteration)
      → Reference version locked during evaluation
      → All outputs scored against same baseline
      → Deterministic ranking
    
    ✓ Ledger-Based Update (Decision Layer Only)
      → Only SRL is updated after decision
      → Not raw KI outputs
      → Only consolidated state stored
      → Convergence history grows monotonically
    """)
    
    print("=" * 80)
    print(f"Convergence History Length: {decision['convergence_history_length']} iterations")
    print("=" * 80)


# ============================================================================
# PING-PONG COMPARISON
# ============================================================================

def test_ping_pong_prevention():
    """
    Demonstrate how SRL prevents Ping-Pong degradation.
    
    Without SRL: A → B → A → B (Drift)
    With SRL:   A → Ref, B → Ref (Stable)
    """
    
    print("\n" * 2)
    print("=" * 80)
    print("PING-PONG PREVENTION DEMONSTRATION")
    print("=" * 80)
    
    orchestrator = MultiKIOrchestrator()
    
    # Simulate 5 iterations of the same question
    query = "Define deterministic behavior in AI systems"
    
    print(f"\nQuery: {query}")
    print("\nRunning 5 iterations (Ping-Pong Scenario)...")
    print("-" * 80)
    
    scores = []
    
    for i in range(5):
        ki_outputs = {
            "claude": f"Deterministic behavior means consistent output for identical inputs (iteration {i})",
            "gpt4": f"System produces repeatable results when given the same parameters (iteration {i})",
            "gemini": f"No randomness in decision path given fixed initialization (iteration {i})"
        }
        
        decision = orchestrator.process_query(query, ki_outputs)
        final_score = decision['final_score']
        scores.append(final_score)
        
        print(f"  Iteration {i+1}: Winner={decision['winner']:7} | "
              f"Score={final_score:6.2f}/100")
    
    print("\n" + "-" * 80)
    print("Analysis:")
    print("-" * 80)
    
    avg_score = sum(scores) / len(scores)
    variance = sum((s - avg_score) ** 2 for s in scores) / len(scores)
    trend = "Improving" if scores[-1] > scores[0] else "Stable" if abs(scores[-1] - scores[0]) < 5 else "Degrading"
    
    print(f"  Average Score:  {avg_score:.2f}/100")
    print(f"  Score Variance: {variance:.2f}")
    print(f"  Trend:          {trend}")
    
    print("""
    Expected (with SRL):
    - Scores remain stable around same baseline
    - No accumulating drift
    - Consistent winner selection
    
    Prevention Mechanism:
    - All KI outputs evaluated against immutable reference
    - No KI-to-KI feedback allowed
    - SRL enforces stability boundary
    """)
    
    print("=" * 80)


# ============================================================================
# RUN TESTS
# ============================================================================

if __name__ == '__main__':
    test_multi_ki_convergence()
    test_ping_pong_prevention()
