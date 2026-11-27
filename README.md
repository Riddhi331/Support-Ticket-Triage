# 🎫 Support Ticket Triage System

An intelligent customer support ticket triage system that automatically classifies support tickets by category and priority, while routing uncertain or suspicious tickets for human review.

Built as part of a technical assignment to demonstrate Python development, classification logic, confidence-based decision-making, error handling, testing, and system design.

## 🚀 Live Demo

**Streamlit Dashboard:** https://support-ticket-triage-c6u5rjeuqgttjavrefvvna.streamlit.app/

**GitHub Repository:** https://github.com/Riddhi331/Support-Ticket-Triage

## 📌 Problem Statement

Customer support teams receive hundreds of tickets every day. Manually reading, categorizing, prioritizing, and routing each ticket takes time and can delay responses to urgent customer issues.

This project aims to automate the initial ticket triage process.

The system:
- Reads customer support tickets from a CSV file.
- Predicts the category of each ticket.
- Assigns a priority level.
- Evaluates classification confidence.
- Routes uncertain or suspicious tickets to human review.
- Generates structured reports for further analysis.

## ✨ Key Features

- **Automatic Classification:** Categorizes tickets into Billing, Technical, Account, Shipping, and Other.
- **Priority Detection:** Assigns Low, Medium, High, or Urgent priority.
- **Confidence-Based Routing:** Sends uncertain predictions for human review.
-