# n8n Setup Guide - Gmail Integration

The `fraud_agent.json` workflow includes a **Gmail** node to send emails to customers. To make this work, you need to configure your Gmail credentials in n8n.

## Prerequisites

- A Google Cloud Platform (GCP) Project.
- OAuth 2.0 Credentials enabled for the project (Client ID and Client Secret).

## Steps

1. **Access n8n**
   Open your browser and navigate to `http://localhost:5679`.

2. **Setup Credentials**

   - Click on **Credentials** in the left sidebar.
   - Click **Add Credential**.
   - Search for **Gmail OAuth2 API**.
   - Enter your **Client ID** and **Client Secret** from Google Cloud Console.
   - Follow the instructions to authorizations (requires setting the Redirect URI in GCP to `http://localhost:5679/rest/oauth2-credential/callback`).
   - Save the credential.

3. **Import Workflow**

   - Click on **Workflows** > **Add Workflow**.
   - Click the **menu** (three dots top right) > **Import from File**.
   - Select `project/agent/n8n_workflows/fraud_agent.json`.

4. **Link Credentials**

   - Double click the **Gmail** node.
   - In the **Credentials** dropdown, select the Gmail credential you just created.
   - Save the workflow.

5. **Activate**
   - Toggle the **Active** switch to ON.

Now, whenever the Fraud Detection system triggers the agent, an email will be sent via your Gmail account!
