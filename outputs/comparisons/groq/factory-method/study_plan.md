# Factory Method Study Plan

**Overview**  
The Factory Method is a creational design pattern that moves object creation out of client code and into a dedicated method. By delegating instantiation to subclasses, the pattern promotes flexibility, extensibility, and adherence to the Single Responsibility Principle (SRP).  

---

## 1. Definition & Core Idea  
- **What it is**: A pattern that replaces direct constructor calls with a *factory method* that subclasses override to create concrete objects.  
- **Why it matters**: It decouples the code that uses objects from the code that creates them, enabling easier substitution and testing.  
- **Source**: *S1* – *Chapitre 3. Partie 1.pdf*, p. 8  

## 2. Objectives & Benefits  
- **Encapsulate instantiation** of concrete objects.  
- **Remove creation logic** from the main codebase.  
- **Follow SRP** by separating the “what” (interface) from the “how” (factory).  
- **Increase flexibility and reuse** of components.  
- **Source**: *S3* – *Chapitre 3. Partie 1.pdf*, p. 9  

## 3. Pattern Structure (Conceptual)  
- **Abstract Factory**: Declares the factory method (`create_metric()` in the example).  
- **Concrete Factory**: Implements the factory method to return a specific product (`AccuracyCreator`, `F1Creator`).  
- **Product Interface**: Defines the operations that concrete products must implement (`Metric.evaluate`).  
- **Concrete Product**: Implements the product interface (`AccuracyMetric`, `F1Metric`).  

> **Note**: The provided notes do not explicitly describe the structural roles in the pattern. The above outline is a standard interpretation of the Factory Method and is not directly cited from the course material.  

## 4. Practical Machine‑Learning Example  
- **Interface**: `Metric` with `evaluate(y_true, y_pred)`.  
- **Concrete Metrics**:  
  - `AccuracyMetric` → uses `sklearn.metrics.accuracy_score`.  
  - `F1Metric` → uses `sklearn.metrics.f1_score` (macro mode).  
- **Abstract Factory**: `MetricCreator` with `create_metric()`.  
- **Concrete Factories**:  
  - `AccuracyCreator` → returns an `AccuracyMetric`.  
  - `F1Creator` → returns an `F1Metric`.  
- **Pipeline Integration**: Replace hard‑coded metric calls with a metric factory to allow dynamic selection.  
- **Source**: *S2* – *Chapitre 3. Partie 1.pdf*, p. 16  

## 5. Contextual Rationale for ML Pipelines  
- **Problem**: Hard‑coding evaluation metrics limits testing and adaptability to new requirements.  
- **Solution**: Factory Method lets the pipeline request a metric from a factory, making it easy to swap metrics without touching the core logic.  
- **Source**: *S4* – *Chapitre 3. Partie 1.pdf*, p. 15  

---  

### Common Mistakes  
The notes do not discuss common pitfalls or mistakes related to the Factory Method, so no examples can be provided from the research.  

---  

**Next Steps**  
1. Review the example code in *S2* to see the pattern in action.  
2. Experiment by adding a new metric (e.g., `RecallMetric`) and a corresponding factory.  
3. Refactor an existing pipeline to use the factory instead of direct constructor calls.  

Happy studying!
