# TrustLens AI

## A Multi-Factor Behavioral Customer Trust Index (CTI) Framework for Proactive Customer Trust Assessment in E-Commerce

TrustLens AI is an AI-based customer trust and risk assessment system designed for e-commerce environments. The system analyzes multiple dimensions of customer behavior and combines behavioral indicators with an existing Isolation Forest anomaly detection model to generate a Customer Trust Index (CTI).

The system further uses an Adaptive Seller Protection Engine (ASPE) to recommend appropriate seller-protection actions based on the customer's trust level and detected risk.

---
## Live Demo

🔗 https://trust-lens-ai-pi.vercel.app/

## 🎥 Project Demonstration

🔗 [Watch TrustLens AI Demo](https://drive.google.com/file/d/16aJtTjOBTuGTGbKjRrxoqzEIYaYScdJ7/view?usp=sharing)
---

## 🚀 Project Overview

In traditional e-commerce platforms, customer risk is often evaluated using isolated indicators such as return frequency, refund requests, disputes, or suspicious account activity.

TrustLens AI provides a multi-factor approach by combining different behavioral dimensions into a unified Customer Trust Index.

The system evaluates:

- Return behavior
- Account integrity
- Customer interactions
- Return evidence
- Purchase engagement
- Anomaly detection

These factors are combined to produce a Customer Trust Index (CTI), which is then used along with the Isolation Forest prediction to determine the customer's trust level and recommended seller-protection actions.

---

## 🎯 Objectives

The main objectives of TrustLens AI are:

1. Assess customer trust using multiple behavioral factors.
2. Generate a unified Customer Trust Index (CTI).
3. Detect potentially anomalous customer behavior using Isolation Forest.
4. Provide proactive seller-protection recommendations.
5. Store customer trust assessments for future reference.
6. Provide a web-based interface for customer analysis and monitoring.

---

## 🏗️ System Architecture

```text
                    ┌─────────────────────┐
                    │      MySQL DB       │
                    │                     │
                    │ Customers           │
                    │ Orders              │
                    │ Returns             │
                    │ Security            │
                    │ Interactions        │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ DB Feature Builder  │
                    │                     │
                    │ Raw data → Features │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   Feature Builder   │
                    │                     │
                    │ Model-ready inputs  │
                    └──────────┬──────────┘
                               │
              ┌────────────────┴────────────────┐
              ▼                                 ▼
    ┌───────────────────┐             ┌───────────────────┐
    │ Behaviour Engine  │             │ Isolation Forest  │
    │                   │             │       E1          │
    │ RBS               │             │                   │
    │ AIS               │             │ Normal / Risk     │
    │ CIS               │             │                   │
    │ RES               │             └─────────┬─────────┘
    │ PES               │                       │
    │ CTI               │                       │
    └─────────┬─────────┘                       │
              │                                 │
              └────────────────┬────────────────┘
                               ▼
                    ┌─────────────────────┐
                    │       ASPE          │
                    │                     │
                    │ Adaptive Seller     │
                    │ Protection Engine   │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Trust Assessment    │
                    │                     │
                    │ Trust Level         │
                    │ Recommended Action  │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   Flask Web App     │
                    │                     │
                    │ Customer Dashboard  │
                    │ Analytics           │
                    │ Reports             │
                    └─────────────────────┘
