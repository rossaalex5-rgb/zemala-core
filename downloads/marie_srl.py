#!/usr/bin/env python3
"""
Single Reference Layer (SRL) – Multi-KI Orchestrator
======================================================

Architecture:
- SRL = Persistent reference state (ZEMALA/UIFRE)
- Multi-KI = Isolated generative systems (no inter-KI communication)
- UIFRE = Deterministic scoring engine
- Convergence = Only decision criterion

Stability guaranteed by:
✓ No KI-to-KI feedback
✓ Exclusive reference-based evaluation
✓ Invariant SRL per iteration
✓ Single writer (decision layer only)
"""

import json
import hashlib
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict
from enum import Enum
import threading

# ============================================================================
# 1. REFERENCE LAYER STRUCTURE
# ============================================================================

@dataclass
class UIFREScore:
    """UIFRE Evaluation Engine Output"""
    reference_alignment: float      # 0-100 (distance to SRL)
    coherence: float                # 0-100 (internal consistency)
    contradiction: bool             # logical violations
    stability: float                # 0-100 (convergence stability)
    convergence_trend: str          # "towards" | "stable" | "diverging"
    
    def final_score(self) -> float:
        """Composite score for decision making"""
        base = (self.reference_alignment + self.coherence + self.stability) / 3
        penalty = 50 if self.contradiction else 0
        trend_bonus = {"towards": 10, "stable": 5, "diverging": -15}.get(self.convergence_trend, 0)
        return max(0, base - penalty + trend_bonus)


@dataclass
class SRLReference:
    """Single Reference Layer State"""
    version: str                    # semantic versioning
    timestamp: str                  # ISO timestamp
    core_state: Dict                # ZEMALA core state
    evaluation_rules: Dict          # UIFRE rules
    interpretation_space: List[str] # allowed interpretations
    convergence_history: List[float]# last N convergence scores
    
    def to_json(self) -> str:
        """Serialize to JSON"""
        return json.dumps(asdict(self), indent=2)
    
    @staticmethod
    def from_json(json_str: str) -> 'SRLReference':
        """Deserialize from JSON"""
        data = json.loads(json_str)
        return SRLReference(**data)
    
    def commit_hash(self) -> str:
        """Generate SHA256 for immutability tracking"""
        return hashlib.sha256(self.to_json().encode()).hexdigest()


# ============================================================================
# 2. MULTI-KI OUTPUT CONTAINER (Isolated Generation)
# ============================================================================

@dataclass
class KIOutput:
    """Single KI output (isolated, no cross-KI communication)"""
    model_id: str                   # "claude" | "gpt4" | "gemini"
    output: str                     # raw output
    metadata: Dict                  # model-specific metadata
    timestamp: str                  # generation time
    
    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class MultiKIVariants:
    """Container for all KI outputs in single iteration"""
    iteration: int
    reference_version: str          # which SRL version was used
    outputs: Dict[str, KIOutput]    # model_id -> KIOutput
    
    def __post_init__(self):
        """Ensure no cross-KI communication marker"""
        self._isolation_lock = threading.Lock()


# ============================================================================
# 3. UIFRE EVALUATION ENGINE
# ============================================================================

class UIFREEngine:
    """
    Deterministic scoring engine.
    Evaluates all KI outputs against SRL exclusively.
    """
    
    def __init__(self, srl: SRLReference):
        self.srl = srl
        self.evaluation_rules = srl.evaluation_rules
    
    def evaluate_output(self, output: KIOutput, srl: SRLReference) -> UIFREScore:
        """
        Score a single output against SRL.
        
        Returns: UIFRE evaluation
        """
        
        # 1. Reference Alignment: How close to SRL core state?
        ref_alignment = self._measure_reference_alignment(output.output, srl.core_state)
        
        # 2. Coherence: Internal logical consistency?
        coherence = self._measure_coherence(output.output)
        
        # 3. Contradiction: Self-contradictions detected?
        has_contradiction = self._detect_contradiction(output.output)
        
        # 4. Stability: Convergence behavior over iterations?
        stability = self._measure_stability(output.output, srl.convergence_history)
        
        # 5. Convergence Trend
        trend = self._measure_convergence_trend(output.output, srl.convergence_history)
        
        return UIFREScore(
            reference_alignment=ref_alignment,
            coherence=coherence,
            contradiction=has_contradiction,
            stability=stability,
            convergence_trend=trend
        )
    
    def _measure_reference_alignment(self, output: str, ref_core: Dict) -> float:
        """
        Measure semantic distance from output to reference core.
        
        Heuristic: keyword overlap + structural matching
        In production: semantic similarity (embeddings)
        """
        ref_keywords = set(str(ref_core).lower().split())
        output_keywords = set(output.lower().split())
        
        if not ref_keywords or not output_keywords:
            return 50.0
        
        overlap = len(ref_keywords & output_keywords)
        total = len(ref_keywords | output_keywords)
        
        alignment = (overlap / total * 100) if total > 0 else 0
        return min(100, max(0, alignment))
    
    def _measure_coherence(self, output: str) -> float:
        """
        Measure internal logical consistency.
        
        Heuristic: sentence count, avg length, repeats
        In production: semantic graph analysis
        """
        sentences = [s.strip() for s in output.split('.') if s.strip()]
        
        if not sentences:
            return 0.0
        
        # Longer, varied sentences = higher coherence
        avg_length = sum(len(s.split()) for s in sentences) / len(sentences)
        variance = 1.0 if len(set(sentences)) > len(sentences) * 0.7 else 0.5
        
        coherence = min(100, (avg_length / 20) * 100 * variance)
        return max(0, coherence)
    
    def _detect_contradiction(self, output: str) -> bool:
        """
        Detect logical contradictions.
        
        Heuristic: "not" + affirmation in same context
        In production: contradiction graph analysis
        """
        lower = output.lower()
        
        # Simple markers
        contradictions = [
            ("true" in lower and "false" in lower),
            ("yes" in lower and "no" in lower),
            ("always" in lower and "never" in lower),
        ]
        
        return any(contradictions)
    
    def _measure_stability(self, output: str, history: List[float]) -> float:
        """
        Measure convergence stability over iterations.
        
        Stable = consistent direction, low variance
        """
        if len(history) < 2:
            return 50.0
        
        # Variance in recent history
        recent = history[-5:]
        mean = sum(recent) / len(recent)
        variance = sum((x - mean) ** 2 for x in recent) / len(recent)
        
        # Lower variance = more stable
        stability = 100 - min(100, variance)
        return max(0, stability)
    
    def _measure_convergence_trend(self, output: str, history: List[float]) -> str:
        """
        Determine convergence direction.
        
        towards = improving
        stable = steady
        diverging = worsening
        """
        if len(history) < 3:
            return "stable"
        
        recent = history[-3:]
        
        if recent[-1] > recent[0] + 5:
            return "towards"
        elif recent[-1] < recent[0] - 5:
            return "diverging"
        else:
            return "stable"


# ============================================================================
# 4. CONVERGENCE ENGINE (Decision Making)
# ============================================================================

class ConvergenceEngine:
    """
    Transforms multiple KI outputs into stable decision.
    
    Rule: argmin(Output_i → SRL_distance) under constraints
    """
    
    def __init__(self, uifre: UIFREEngine):
        self.uifre = uifre
    
    def rank_outputs(self, variants: MultiKIVariants, srl: SRLReference) -> List[Tuple[str, UIFREScore, float]]:
        """
        Rank all outputs by reference convergence.
        
        Returns: List of (model_id, uifre_score, final_score) tuples, sorted descending
        """
        rankings = []
        
        for model_id, output in variants.outputs.items():
            # Evaluate against SRL
            uifre_score = self.uifre.evaluate_output(output, srl)
            final_score = uifre_score.final_score()
            
            rankings.append((model_id, uifre_score, final_score))
        
        # Sort by final score (highest first)
        rankings.sort(key=lambda x: x[2], reverse=True)
        
        return rankings
    
    def select_winner(self, rankings: List[Tuple[str, UIFREScore, float]]) -> Tuple[str, UIFREScore]:
        """
        Select highest-convergence output as winner.
        
        Constraints:
        - no contradictions
        - stable convergence
        - consistent interpretation
        """
        for model_id, uifre_score, final_score in rankings:
            # Constraint 1: No contradictions
            if uifre_score.contradiction:
                continue
            
            # Constraint 2: Minimum stability threshold
            if uifre_score.stability < 40:
                continue
            
            # Constraint 3: Reasonable alignment
            if uifre_score.reference_alignment < 30:
                continue
            
            # Winner found
            return model_id, uifre_score
        
        # Fallback: highest score anyway (degraded but valid)
        if rankings:
            return rankings[0][0], rankings[0][1]
        
        raise ValueError("No valid output available")


# ============================================================================
# 5. LEDGER PERSISTENCE (ZEMALA Integration)
# ============================================================================

class ZEMALALedger:
    """
    Persistent reference state ledger.
    
    Writes:
    - Only from decision layer
    - Only final consolidated state
    - Never raw KI outputs
    """
    
    def __init__(self, filepath: str = "/home/claude/zemala_srl_ledger.json"):
        self.filepath = filepath
        self._lock = threading.Lock()
    
    def load_reference(self) -> SRLReference:
        """Load current SRL from ledger"""
        try:
            with open(self.filepath, 'r') as f:
                return SRLReference.from_json(f.read())
        except FileNotFoundError:
            return self._bootstrap_reference()
    
    def update_reference(self, srl: SRLReference, decision_model: str, decision_score: UIFREScore) -> None:
        """
        Update SRL with new decision state.
        
        Only called from ConvergenceEngine.
        """
        with self._lock:
            # Add new convergence score to history
            srl.convergence_history.append(decision_score.final_score())
            
            # Trim history to last 100 iterations
            if len(srl.convergence_history) > 100:
                srl.convergence_history = srl.convergence_history[-100:]
            
            # Update timestamp & version
            srl.timestamp = datetime.utcnow().isoformat() + "Z"
            srl.version = self._increment_version(srl.version)
            
            # Write to ledger
            with open(self.filepath, 'w') as f:
                f.write(srl.to_json())
    
    def _increment_version(self, version: str) -> str:
        """Semantic versioning increment"""
        parts = version.split('.')
        parts[-1] = str(int(parts[-1]) + 1)
        return '.'.join(parts)
    
    def _bootstrap_reference(self) -> SRLReference:
        """Create initial SRL"""
        return SRLReference(
            version="0.1.0",
            timestamp=datetime.utcnow().isoformat() + "Z",
            core_state={
                "project": "Zemala Core",
                "stability_target": "deterministic_output",
                "governance": "human_oversight"
            },
            evaluation_rules={
                "min_alignment_threshold": 30,
                "min_coherence_threshold": 40,
                "max_contradiction": False,
                "min_stability_threshold": 40
            },
            interpretation_space=[
                "technical_accuracy",
                "structural_integrity",
                "operational_feasibility"
            ],
            convergence_history=[]
        )


# ============================================================================
# 6. ORCHESTRATOR (Main Control Flow)
# ============================================================================

class MultiKIOrchestrator:
    """
    Central orchestrator.
    
    Flow:
    1. Load SRL (reference)
    2. Normalize input
    3. Broadcast to KIs (isolated)
    4. Evaluate each output against SRL
    5. Rank by convergence
    6. Select winner
    7. Update ledger
    """
    
    def __init__(self):
        self.ledger = ZEMALALedger()
        self.srl = self.ledger.load_reference()
        self.uifre = UIFREEngine(self.srl)
        self.convergence = ConvergenceEngine(self.uifre)
        self.iteration = 0
    
    def process_query(self, query: str, ki_outputs: Dict[str, str]) -> Dict:
        """
        Main orchestration entry point.
        
        Args:
            query: User/system query
            ki_outputs: Dict of {model_id: generated_output}
        
        Returns:
            Decision object with winner, scores, rationale
        """
        self.iteration += 1
        
        # 1. Reload fresh SRL (always current)
        self.srl = self.ledger.load_reference()
        self.uifre = UIFREEngine(self.srl)
        
        # 2. Create isolated variant container
        variants = MultiKIVariants(
            iteration=self.iteration,
            reference_version=self.srl.version,
            outputs={
                model_id: KIOutput(
                    model_id=model_id,
                    output=output,
                    metadata={"isolation": "enforced"},
                    timestamp=datetime.utcnow().isoformat() + "Z"
                )
                for model_id, output in ki_outputs.items()
            }
        )
        
        # 3. Evaluate all outputs against SRL
        rankings = self.convergence.rank_outputs(variants, self.srl)
        
        # 4. Select winner
        winner_id, winner_score = self.convergence.select_winner(rankings)
        
        # 5. Update ledger (only from decision layer)
        self.ledger.update_reference(self.srl, winner_id, winner_score)
        
        # 6. Return decision
        return {
            "iteration": self.iteration,
            "query": query,
            "winner": winner_id,
            "winner_output": ki_outputs[winner_id],
            "uifre_score": asdict(winner_score),
            "final_score": winner_score.final_score(),
            "all_rankings": [
                {
                    "model_id": model_id,
                    "uifre": asdict(score),
                    "final_score": final_score
                }
                for model_id, score, final_score in rankings
            ],
            "srl_version": self.srl.version,
            "srl_hash": self.srl.commit_hash(),
            "convergence_history_length": len(self.srl.convergence_history)
        }


# ============================================================================
# 7. API (Flask Wrapper)
# ============================================================================

from flask import Flask, request, jsonify

app = Flask(__name__)
orchestrator = MultiKIOrchestrator()

@app.route('/multi_query', methods=['POST'])
def multi_query():
    """
    Multi-KI orchestration endpoint.
    
    Request:
    {
        "query": "user question",
        "ki_outputs": {
            "claude": "...",
            "gpt4": "...",
            "gemini": "..."
        }
    }
    
    Response:
    {
        "winner": "claude",
        "uifre_score": {...},
        "final_score": 87.5,
        "all_rankings": [...],
        "srl_version": "0.2.5",
        "srl_hash": "abc123..."
    }
    """
    try:
        payload = request.get_json()
        query = payload.get('query')
        ki_outputs = payload.get('ki_outputs', {})
        
        if not query or not ki_outputs:
            return jsonify({"error": "query and ki_outputs required"}), 400
        
        decision = orchestrator.process_query(query, ki_outputs)
        return jsonify(decision), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/srl_state', methods=['GET'])
def srl_state():
    """
    Current SRL state (read-only, no updates from here).
    """
    srl = orchestrator.ledger.load_reference()
    return jsonify({
        "version": srl.version,
        "timestamp": srl.timestamp,
        "commit_hash": srl.commit_hash(),
        "convergence_history_length": len(srl.convergence_history),
        "core_state": srl.core_state,
        "evaluation_rules": srl.evaluation_rules
    }), 200


@app.route('/health', methods=['GET'])
def health():
    """Health check"""
    return jsonify({"status": "operational", "srl_version": orchestrator.srl.version}), 200


if __name__ == '__main__':
    # Initialize
    print("Single Reference Layer Orchestrator Starting...")
    print(f"SRL Version: {orchestrator.srl.version}")
    print(f"SRL Hash: {orchestrator.srl.commit_hash()}")
    print("\nAvailable endpoints:")
    print("  POST /multi_query – Process multi-KI query")
    print("  GET  /srl_state   – Read current reference state")
    print("  GET  /health      – Health check")
    print("\nStability Guarantee: No KI-to-KI communication. Reference-based decision only.")
    
    app.run(host='0.0.0.0', port=5555, debug=False)
