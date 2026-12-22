**Factory Method Quiz**

1. What is the primary function of the Factory Method pattern?  
   A. Replace constructors with static methods  
   B. Delegate object instantiation to a specific method  
   C. Provide a global instance of a class  
   D. Enforce singleton behavior  

2. What does the Factory Method delegate?  
   A. Method overriding  
   B. Object instantiation  
   C. Data persistence  
   D. Exception handling  

3. What benefit does allowing subclasses to decide which type of object to create provide?  
   A. Faster execution  
   B. Enhanced flexibility and extensibility  
   C. Reduced memory usage  
   D. Simplified syntax  

4. Which of the following is an objective of the Factory Method?  
   A. Encapsulate instantiation of concrete objects  
   B. Encapsulate algorithm logic  
   C. Encapsulate data storage  
   D. Encapsulate UI rendering  

5. Which design principle is followed by separating responsibilities in the Factory Method?  
   A. Open/Closed Principle  
   B. Single Responsibility Principle  
   C. Liskov Substitution Principle  
   D. Interface Segregation Principle  

6. In the machine‑learning example, what interface is defined for metrics?  
   A. MetricEvaluator  
   B. Metric  
   C. EvaluationMetric  
   D. MetricInterface  

7. Which concrete metric uses `sklearn.metrics.accuracy_score`?  
   A. F1Metric  
   B. AccuracyMetric  
   C. RecallMetric  
   D. PrecisionMetric  

8. Which concrete metric uses `sklearn.metrics.f1_score` in macro mode?  
   A. AccuracyMetric  
   B. RecallMetric  
   C. F1Metric  
   D. PrecisionMetric  

9. What is the role of the `MetricCreator` abstract factory?  
   A. To implement the evaluate method  
   B. To declare the factory method `create_metric()`  
   C. To store metric results  
   D. To configure the pipeline  

10. Why is the Factory Method useful in machine‑learning pipelines?  
    A. It reduces code size  
    B. It improves flexibility by allowing dynamic metric selection  
    C. It speeds up training  
    D. It eliminates the need for evaluation metrics  

---

## Answer Key

1. **B** — The Factory Method delegates object instantiation to a specific method instead of calling a constructor directly. **[S1]**  
2. **B** — The pattern delegates the creation of objects to a factory method. **[S1]**  
3. **B** — Allowing subclasses to decide which type of object to create enhances flexibility and extensibility. **[S1]**  
4. **A** — Encapsulating the instantiation of concrete objects is listed as an objective. **[S3]**  
5. **B** — The pattern follows SRP by separating responsibilities. **[S3]**  
6. **B** — The example defines an interface named `Metric`. **[S2]**  
7. **B** — `AccuracyMetric` uses `sklearn.metrics.accuracy_score`. **[S2]**  
8. **C** — `F1Metric` uses `sklearn.metrics.f1_score` in macro mode. **[S2]**  
9. **B** — `MetricCreator` declares the factory method `create_metric()`. **[S2]**  
10. **B** — Using the Factory Method improves flexibility by allowing dynamic selection of metrics. **[S4]**
