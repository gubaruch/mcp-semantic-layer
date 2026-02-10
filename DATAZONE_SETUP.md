# DataZone Setup Guide

## Quick Console Setup (5 minutes)

### Step 1: Open DataZone Console
Open this URL in your browser:
```
https://console.aws.amazon.com/datazone/home?region=us-east-1#/domains/dzd-drrffqhrknpmlj
```

### Step 2: Create Environment
1. Click on **"governed-truth-project"**
2. Go to **"Environments"** tab
3. Click **"Create environment"**
4. Select **"Data Lake"** blueprint
5. Name: `governed-truth-env`
6. Click **"Create"**
7. Wait ~2 minutes for it to provision

### Step 3: Create Data Source
1. Still in the project, go to **"Data sources"** tab
2. Click **"Create data source"**
3. Configuration:
   - **Name**: `governed-truth-glue-source`
   - **Environment**: Select `governed-truth-env` (from step 2)
   - **Source type**: AWS Glue
   - **Database**: `governed_truth_db`
   - **Tables**: Select all (customers_good, customers_bad, transactions, products)
4. Click **"Create and run"**
5. Wait ~3-5 minutes for the run to complete

### Step 4: Verify Assets Published
1. Go to **"Catalog"** → **"Assets"**
2. You should see 4 assets:
   - customers_good
   - customers_bad  
   - transactions
   - products

### Step 5: Subscribe to Assets (Optional for testing)
For each asset:
1. Click on the asset
2. Click **"Subscribe"**
3. Select your project
4. Click **"Submit request"**
5. Approve the subscription request

## Alternative: Use AWS CLI

If you prefer CLI, here are the commands:

```bash
# Set variables
DOMAIN_ID="dzd-drrffqhrknpmlj"
PROJECT_ID="4i887re6kigron"
REGION="us-east-1"

# Create environment (requires blueprint ID - get from console)
aws datazone create-environment \
  --domain-identifier $DOMAIN_ID \
  --project-identifier $PROJECT_ID \
  --name governed-truth-env \
  --environment-blueprint-identifier <BLUEPRINT_ID> \
  --region $REGION

# Create data source (after environment is ready)
aws datazone create-data-source \
  --domain-identifier $DOMAIN_ID \
  --project-identifier $PROJECT_ID \
  --environment-identifier <ENV_ID> \
  --name governed-truth-glue-source \
  --type GLUE \
  --configuration '{"glueRunConfiguration":{"relationalFilterConfigurations":[{"databaseName":"governed_truth_db"}]}}' \
  --enable-setting ENABLED \
  --region $REGION

# Run the data source
aws datazone start-data-source-run \
  --domain-identifier $DOMAIN_ID \
  --data-source-identifier <DATA_SOURCE_ID> \
  --region $REGION
```

## After Setup

Once the data source run completes, you can:

1. **Run Data Quality Evaluations:**
   ```bash
   cd governed-truth-mcp
   python samples/deploy.py --stack-name governed-truth-demo --region us-east-1
   ```

2. **Test the MCP Server:**
   ```bash
   python server.py
   ```

3. **Configure in your MCP client** (e.g., Claude Desktop):
   ```json
   {
     "mcpServers": {
       "governed-truth": {
         "command": "python",
         "args": ["/Users/gubaruch/semantic_layer/governed-truth-mcp/server.py"]
       }
     }
   }
   ```

## Your Configuration

- **Domain ID**: `dzd-drrffqhrknpmlj`
- **Project ID**: `4i887re6kigron`
- **Region**: `us-east-1`
- **Glue Database**: `governed_truth_db`
- **Tables**: customers_good, customers_bad, transactions, products
