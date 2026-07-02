# OpsDrishti — Demo Showcase Guide

This guide is designed to help you present OpsDrishti to real DevOps engineers, showcasing its practical value, UI/UX, and deep technical integration.

## 🎬 Presentation Flow

### 1. The Dashboard (The "Single Pane of Glass")
**Goal**: Show how OpsDrishti surfaces actionable intelligence over raw data.
* **Open `http://localhost:5173/`**
* **Talk Track**: "Traditional Jenkins gives you a list of green and red balls. OpsDrishti gives you a modern, premium dashboard. Notice the real-time system status in the sidebar, the aggregated metrics, and the Pipeline Visualization. It translates raw build history into a trend chart and a live activity feed so you instantly know *what* is happening and *where*."
* **Action**: Point out the live system status indicators (Jenkins, Docker, AWS).

### 2. Command Palette (The Developer Experience)
**Goal**: Show the speed and keyboard-first nature of the tool.
* **Action**: Press `Ctrl+K`.
* **Talk Track**: "DevOps engineers live on the keyboard. We built a command palette inspired by tools like Raycast. You can navigate, trigger actions, or even ask quick DevOps questions without ever touching your mouse."

### 3. AI Assistant (The Knowledge Base)
**Goal**: Show conversational context and generative capabilities.
* **Action**: Use the Command Palette to select "Optimize Docker images" or navigate to the AI Assistant.
* **Talk Track**: "OpsDrishti isn't just an interface; it's a domain expert. Powered by Gemini, it understands Docker, Jenkins, AWS, and modern CI/CD best practices."

### 4. Failure Analyzer (The Core Value Prop)
**Goal**: Demonstrate how hours of log-diving are reduced to seconds.
* **Action**: Navigate to the Failure Analyzer.
* **Talk Track**: "This is the core of OpsDrishti. When a build fails, developers usually scroll through thousands of lines of logs to find the single line that matters. Let's look at a real example."
* **Action**: 
    1. Select the "Paste Log" tab.
    2. Open `sample-log-test-failure.txt` from the `demo/` folder and paste it in.
    3. Click "Analyze Failure".
* **Talk Track (While Loading)**: "The AI is parsing the structure, identifying the failed stage, and tracing the root cause."
* **Result**: Show the 7-point analysis. Point out how it identified the exact file (`tests/test_users.py`), the root cause (Database constraint failure triggering a 500), and gave a suggested fix.
* **Action**: Try the "From Jenkins" tab to show how it can automatically pull logs from a real Jenkins server via the API without copy-pasting.

### 5. Webhook Integration (The Automation)
**Goal**: Show how this fits into an existing pipeline.
* **Action**: Open the `demo/Jenkinsfile`.
* **Talk Track**: "You don't even need to open the OpsDrishti dashboard to get this value. You can integrate our Webhook directly into your Jenkins `post { failure { ... } }` block. When a build fails, Jenkins sends the log to OpsDrishti, and OpsDrishti can instantly Slack or email the developer the exact fix before they even ask for it."

## 📂 Included Demo Assets

* `Jenkinsfile`: Example pipeline showing the OpsDrishti webhook integration.
* `sample-log-test-failure.txt`: A realistic Python/Pytest failure involving database constraints.
* `sample-log-docker-failure.txt`: A realistic Node/Docker build failure due to dependency mismatch.

---
*Prepared for OpsDrishti — AI-Powered CI/CD Observability and Failure Diagnosis Platform*
