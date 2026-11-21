package com.neuroexplorer;

import java.util.*;

/**
 * NeuroExplorer Cognitive & ADHD Assessment Scorer
 * Evaluates cognitive domain scores (Memory, Attention, Perception, Logic)
 * against normative performance baselines for children aged 8-12.
 */
public class AssessmentScorer {

    public static class CognitiveResult {
        public int memoryScore;
        public int attentionScore;
        public int perceptionScore;
        public int logicScore;
        public int overallScore;
        public List<String> strengths = new ArrayList<>();
        public List<String> areasForImprovement = new ArrayList<>();
        public String performanceClassification;

        @Override
        public String toString() {
            return String.format(
                "Cognitive Profile: [Memory: %d/25, Attention: %d/25, Perception: %d/25, Logic: %d/25 | Overall: %d%%] Classification: %s",
                memoryScore, attentionScore, perceptionScore, logicScore, overallScore, performanceClassification
            );
        }
    }

    // Expected baseline scores for 8-12 years old group (out of 25)
    public static final int EXPECTED_MEMORY = 18;
    public static final int EXPECTED_ATTENTION = 18;
    public static final int EXPECTED_PERCEPTION = 18;
    public static final int EXPECTED_LOGIC = 18;

    public static CognitiveResult evaluate(int memory, int attention, int perception, int logic) {
        CognitiveResult result = new CognitiveResult();
        result.memoryScore = Math.min(25, Math.max(0, memory));
        result.attentionScore = Math.min(25, Math.max(0, attention));
        result.perceptionScore = Math.min(25, Math.max(0, perception));
        result.logicScore = Math.min(25, Math.max(0, logic));

        int total = result.memoryScore + result.attentionScore + result.perceptionScore + result.logicScore;
        result.overallScore = (int) Math.round((total / 100.0) * 100);

        // Analyze Strengths and Areas for Improvement
        if (result.attentionScore >= 20) result.strengths.add("Attention");
        else if (result.attentionScore < 15) result.areasForImprovement.add("Attention");

        if (result.perceptionScore >= 20) result.strengths.add("Perception");
        else if (result.perceptionScore < 15) result.areasForImprovement.add("Perception");

        if (result.logicScore >= 20) result.strengths.add("Logic");
        else if (result.logicScore < 15) result.areasForImprovement.add("Logic");

        if (result.memoryScore >= 20) result.strengths.add("Memory");
        else if (result.memoryScore < 15) result.areasForImprovement.add("Memory");

        // Performance Classification
        if (result.overallScore >= 85) {
            result.performanceClassification = "Above Average Performance";
        } else if (result.overallScore >= 70) {
            result.performanceClassification = "Average Performance";
        } else if (result.overallScore >= 50) {
            result.performanceClassification = "Moderate Attention & Working Memory Support Needed";
        } else {
            result.performanceClassification = "Comprehensive ADHD Assessment Recommended";
        }

        return result;
    }

    public static void main(String[] args) {
        // Sample runner demonstrating psychometric scoring (matching Fig 6.8 report)
        int mem = (args.length > 0) ? Integer.parseInt(args[0]) : 12;
        int att = (args.length > 1) ? Integer.parseInt(args[1]) : 22;
        int per = (args.length > 2) ? Integer.parseInt(args[2]) : 25;
        int log = (args.length > 3) ? Integer.parseInt(args[3]) : 22;

        CognitiveResult res = evaluate(mem, att, per, log);
        System.out.println("=== NEUROEXPLORER ASSESSMENT EVALUATION ===");
        System.out.println(res);
        System.out.println("Strengths: " + String.join(", ", res.strengths));
        System.out.println("Areas for Improvement: " + String.join(", ", res.areasForImprovement));
    }
}
