# CHAPTER 2: LITERATURE REVIEW

## 2.1 Network Intrusion Detection Systems

### 2.1.1 Evolution of IDS

Intrusion Detection Systems have evolved significantly since their inception in the 1980s. Anderson (1980) introduced the concept of audit trail analysis for detecting security violations, laying the foundation for modern IDS. Denning (1987) proposed the Intrusion Detection Expert System (IDES), which used statistical anomaly detection to identify deviations from normal user behavior.

The evolution can be categorized into three generations:

**First Generation (1980s-1990s)**: Rule-based and signature matching systems. Snort (Roesch, 1999) emerged as the de facto standard open-source IDS, using pattern matching against known attack signatures.

**Second Generation (2000s-2010s)**: Statistical and machine learning approaches. Researchers began applying classical ML algorithms like Decision Trees, Naive Bayes, and Support Vector Machines to network traffic classification.

**Third Generation (2010s-Present)**: Deep learning and ensemble methods. The availability of large labeled datasets (KDD Cup 99, NSL-KDD, CIC-IDS2017) enabled training of complex neural networks.

### 2.1.2 Classification of IDS

**By Detection Method:**
- **Signature-Based**: Maintains database of known attack patterns (Snort, Suricata)
- **Anomaly-Based**: Detects deviations from normal behavior baseline
- **Hybrid**: Combines both approaches

**By Deployment Location:**
- **Network-Based (NIDS)**: Monitors network traffic (focus of this project)
- **Host-Based (HIDS)**: Monitors individual host activities

**By Response:**
- **Passive**: Generates alerts only
- **Active (IPS)**: Can block malicious traffic

---

## 2.2 Machine Learning in Cybersecurity

### 2.2.1 Classical Machine Learning Approaches

**Decision Trees and Random Forests**: Panda et al. (2012) applied Decision Trees to NSL-KDD dataset achieving 81.05% accuracy. Random Forests, introduced by Breiman (2001), improved robustness through ensemble learning.

**Support Vector Machines**: Mukkamala et al. (2002) used SVMs for intrusion detection, achieving high accuracy but suffering from scalability issues with large datasets.

**Naive Bayes**: Amor et al. (2004) demonstrated that Naive Bayes classifiers, despite their simplicity, could achieve competitive performance for network anomaly detection.

**K-Nearest Neighbors**: Liao and Vemuri (2002) applied k-NN for anomaly detection, but computational complexity limited real-time applicability.

### 2.2.2 Unsupervised Learning

**Clustering Approaches**: Portnoy et al. (2001) used k-means clustering for anomaly detection without labeled data. However, determining optimal cluster count remained challenging.

**Isolation Forest**: Liu et al. (2008) introduced Isolation Forest, exploiting the principle that anomalies are "few and different," making them easier to isolate in random trees. This approach forms Pass 1 of our pipeline.

**One-Class SVM**: Schölkopf et al. (2001) proposed One-Class SVM for novelty detection, learning a boundary around normal data points.

---

## 2.3 Ensemble Learning Approaches

### 2.3.1 Theoretical Foundation

Ensemble learning combines multiple models to achieve better performance than any individual model. Dietterich (2000) identified three reasons why ensembles work:

1. **Statistical**: Averaging reduces risk of selecting a poor hypothesis
2. **Computational**: Combining local optima may approximate global optimum
3. **Representational**: Ensemble can represent functions not in individual hypothesis spaces

### 2.3.2 Ensemble Methods in IDS

**Bagging**: Breiman (1996) introduced Bootstrap Aggregating, training multiple models on random subsets of data. Random Forest is a bagging-based ensemble.

**Boosting**: Freund and Schapire (1997) proposed AdaBoost, sequentially training models where each focuses on previously misclassified examples.

**Stacking**: Wolpert (1992) introduced stacked generalization, using a meta-learner to combine base model predictions.

**Voting**: Simple or weighted voting aggregates predictions from multiple models. Our pipeline uses weighted voting based on model confidence.

### 2.3.3 Multi-Classifier Systems for IDS

Giacinto et al. (2003) proposed a multi-classifier system combining neural networks and statistical classifiers for intrusion detection, achieving improved accuracy over single classifiers.

Folino et al. (2005) used ensemble learning with genetic programming for distributed intrusion detection, demonstrating scalability benefits.

However, most existing ensemble approaches combine models of similar types (e.g., multiple decision trees in Random Forest). Our work differs by combining fundamentally different model architectures (statistical, temporal, graph-based, ensemble).

---

## 2.4 Deep Learning for IDS

### 2.4.1 Recurrent Neural Networks

**LSTM Networks**: Hochreiter and Schmidhuber (1997) introduced Long Short-Term Memory networks to address the vanishing gradient problem in RNNs, enabling learning of long-term dependencies.

Kim et al. (2016) applied LSTM to network intrusion detection, treating network flows as sequences. They achieved 98.88% accuracy on NSL-KDD but did not incorporate attention mechanisms.

Yin et al. (2017) proposed RNN-IDS using LSTM for temporal feature learning, demonstrating superior performance over traditional ML methods on KDD Cup 99.

### 2.4.2 Attention Mechanisms

Bahdanau et al. (2015) introduced attention mechanisms for neural machine translation, allowing models to focus on relevant parts of input sequences.

Vaswani et al. (2017) proposed the Transformer architecture with self-attention, revolutionizing sequence modeling.

In IDS context, Yang et al. (2019) applied attention-based LSTM for intrusion detection, showing that attention weights help interpret which flows contribute most to attack detection. Our Pass 2 builds on this work.

### 2.4.3 Convolutional Neural Networks

Wang et al. (2018) used 1D-CNN for network traffic classification, treating packet sequences as time series. CNNs excel at local pattern recognition but struggle with long-range dependencies.

### 2.4.4 Autoencoders

Javaid et al. (2016) applied deep autoencoders for unsupervised anomaly detection, learning compressed representations of normal traffic and flagging reconstruction errors as anomalies.

---

## 2.5 Graph Neural Networks in Security

### 2.5.1 GNN Fundamentals

Graph Neural Networks, introduced by Scarselli et al. (2009), extend deep learning to graph-structured data through message passing between nodes.

Kipf and Welling (2017) proposed Graph Convolutional Networks (GCN), simplifying message passing with spectral graph convolutions.

Veličković et al. (2018) introduced Graph Attention Networks (GAT), using attention mechanisms to weight neighbor contributions. Our Pass 3 implements GAT for flow correlation analysis.

### 2.5.2 GNNs for Cybersecurity

**Malware Detection**: Hou et al. (2017) used GNNs to analyze function call graphs for malware classification.

**Botnet Detection**: Wang et al. (2020) applied GNNs to detect botnets by modeling communication patterns as graphs.

**Network Intrusion Detection**: Lo et al. (2019) proposed E-GraphSAGE for intrusion detection, constructing graphs from network flows. However, their approach required manual feature engineering for graph construction.

Our work differs by automatically constructing flow graphs based on destination port similarity and using multi-head attention for adaptive neighbor weighting.

---

## 2.6 Existing IDS Solutions

### 2.6.1 Commercial Solutions

**Snort**: Open-source signature-based NIDS, widely deployed but limited to known attacks.

**Suricata**: Multi-threaded IDS/IPS with protocol analysis, but still primarily signature-based.

**Darktrace**: Uses unsupervised ML and "self-learning" AI, but proprietary algorithms and high false positive rates reported in practice.

**Cisco Stealthwatch**: Network behavior analysis using ML, but requires extensive tuning and integration with Cisco infrastructure.

### 2.6.2 Research Prototypes

**Kitsune** (Mirsky et al., 2018): Ensemble of autoencoders for online anomaly detection. Achieved 94% accuracy on Mirai botnet but struggled with diverse attack types.

**DeepLog** (Du et al., 2017): LSTM-based system log anomaly detection. Focused on system logs rather than network traffic.

**HELAD** (Doshi et al., 2018): Hybrid ensemble learning for anomaly detection, combining multiple classifiers but limited to traditional ML methods.

### 2.6.3 Benchmark Datasets

**KDD Cup 99**: Widely used but criticized for unrealistic traffic patterns and class imbalance.

**NSL-KDD**: Improved version of KDD Cup 99, removing redundant records.

**CIC-IDS2017**: Modern dataset with realistic traffic and diverse attack types. Used in this project.

**CSE-CIC-IDS2018**: Extended version with additional attack types. Used for cross-validation in this project.

---

## 2.7 Research Gap

Despite extensive research in ML-based intrusion detection, several gaps remain:

### Gap 1: Single-Model Limitations

Most existing work focuses on optimizing a single model architecture. While individual models achieve high accuracy on specific attack types, they struggle with others:

- Statistical models miss temporal attacks
- Temporal models miss coordinated multi-source attacks
- Graph models are computationally expensive for all traffic

**Our Contribution**: Multi-pass pipeline combining complementary model strengths.

### Gap 2: High False Positive Rates

Industry deployments report 30-40% false positive rates, causing alert fatigue. Research prototypes often optimize for accuracy without considering false positive rates.

**Our Contribution**: Explicit optimization for FPR ≤ 15%, achieving 0.14% in practice.

### Gap 3: Lack of Real-Time Systems

Many research prototypes demonstrate high accuracy on offline datasets but lack:
- Real-time packet capture
- Production-ready APIs
- User-friendly dashboards
- Scalability analysis

**Our Contribution**: Complete system with FastAPI backend, React dashboard, and live packet capture.

### Gap 4: Limited Cross-Dataset Validation

Most studies evaluate only on the training dataset or closely related test sets. Generalization to different datasets is rarely validated.

**Our Contribution**: Cross-dataset validation on CSE-CIC-IDS2018, demonstrating generalization capability and identifying limitations.

### Gap 5: Interpretability

Deep learning models are often "black boxes." Security analysts need to understand why a flow was flagged as malicious.

**Our Contribution**: Per-model scores, attention weights, and feature importance analysis provide interpretability.

---

## 2.8 Summary

This literature review establishes that:

1. Traditional signature-based IDS cannot detect novel attacks
2. Single-model ML approaches have inherent limitations
3. Ensemble learning improves robustness but most ensembles combine similar models
4. Deep learning (LSTM, GNN) shows promise but is rarely combined with classical ML
5. Existing solutions suffer from high false positive rates
6. Real-time deployment and cross-dataset validation are underexplored

Our multi-pass pipeline addresses these gaps by combining four fundamentally different model architectures (unsupervised statistical, supervised temporal, graph-based, and ensemble) with weighted aggregation, achieving state-of-the-art performance while maintaining production readiness.

---

**End of Chapter 2**

