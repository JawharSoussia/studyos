## Study Plan – Singleton Design Pattern  

**Overview**  
The Singleton is a creational design pattern that guarantees a class has **exactly one instance** throughout the whole system and provides a **global access point** to that instance. It is especially useful when a resource must be shared (e.g., configuration manager, logger, connection pool). — *Source: [S1] Chapitre 3. Partie 1.pdf, p.21*

---

### 1. Core Objectives of a Singleton  
| Objective | Why it matters |
|-----------|----------------|
| **Control uniqueness** – prevent more than one instance of the class. | Ensures a single source of truth. *[S3] p.22* |
| **Provide a global access point** – the instance can be reached from anywhere. | Simplifies access without passing objects around. *[S3] p.22* |
| **Reduce memory consumption** – avoid duplicating costly objects. | Saves resources when the object is heavyweight. *[S3] p.22* |
| **Ensure consistency** – all parts of the system share the same state. | Guarantees that changes are visible system‑wide. *[S3] p.22* |

---

### 2. Basic Structure in Python  
A minimal Singleton can be written by overriding `__new__` and storing the sole instance in a class‑level variable.  

```python
class Singleton:
    _instance = None                     # class variable holds the unique object

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:        # first call creates the object
            cls._instance = super().__new__(cls)
        return cls._instance            # subsequent calls return the same object

    def __init__(self, value):
        if not hasattr(self, 'value'):   # protect against re‑initialisation
            self.value = value
```

*Source: [S2] Chapitre 3. Partie 1.pdf, p.24*  

---

### 3. How the Implementation Guarantees a Single Instance  
- **Class variable `_instance`** stores the created object; because it belongs to the class, all calls share it.  
- **`__new__` check** (`if cls._instance is None`) creates the object only once.  
- **`__init__` guard** (`if not hasattr(self, 'value')`) prevents the constructor from overwriting the state on later calls.  

The test code in the notes confirms the behavior:

```python
a = Singleton(10)
b = Singleton(20)
print(a is b)      # True – both names refer to the same object
print(a.value)     # 10 – the first value persists
print(b.value)     # 10 – b points to the same instance as a
```

*Source: [S2] p.24*  

---

### 4. When to Use (and Not Use) a Singleton  
- **Use** when you need a single, shared resource such as configuration, logging, or a connection pool. This aligns with the objectives of memory saving and state consistency.  
- **Avoid** if the global state can lead to hidden dependencies, make testing harder, or if multiple instances would be harmless. *(The provided material does not discuss drawbacks, so this point is limited to the “useful for shared resources” statement from [S1] p.21.)*  

---

### 5. Common Pitfalls (as noted in the material)  
- **Multiple `__init__` calls**: Without the guard (`if not hasattr(self, 'value')`), later constructions could unintentionally reset the instance’s state. The notes explicitly warn that `__init__` may be called several times and the condition protects against re‑initialisation.  
*Source: [S2] p.24*  

---

### 6. Quick Checklist for Implementing a Singleton  
| ✅ Checklist Item | Explanation |
|-------------------|-------------|
| Define a **class‑level variable** (e.g., `_instance = None`). | Holds the sole instance. |
| Override **`__new__`** to create the object only if `_instance` is `None`. | Guarantees one creation. |
| Return `_instance` from **`__new__`** for every call. | Provides global access. |
| Protect **`__init__`** with a guard (`hasattr` or similar). | Prevents state reset on subsequent calls. |
| Verify with **identity test** (`a is b`). | Confirms single instance. |

*All points derived from the implementation example in [S2] p.24.*  

---  

**End of Study Plan**.
