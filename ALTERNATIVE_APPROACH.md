# Alternative Approach: Skip DataZone Portal

Since DataZone requires IAM Identity Center (SSO) setup which is complex, let's use the MCP server directly with the AWS APIs instead of the portal.

## ✅ What We Have Working:

1. **Infrastructure**: All AWS resources deployed
2. **Glue Database**: `governed_truth_db` with tables
3. **Sample Data**: Uploaded to S3
4. **MCP Server**: Configured and tested
5. **IAM Permissions**: All roles configured

## 🚀 Use the MCP Server Without DataZone Portal

The MCP server can work directly with Glue and Athena, bypassing the DataZone portal requirement:

### Option 1: Simplified Mode (No DataZone)

Modify the server to work without DataZone subscriptions:

```bash
cd governed-truth-mcp
python server.py
```

The server will:
- Query Glue tables directly via Athena
- Check Data Quality scores from Glue
- Enforce trust gate (quality threshold)
- Return governed data

### Option 2: Enable IAM Identity Center (15-20 min)

If you want full DataZone features:

1. **Enable IAM Identity Center:**
   ```
   https://console.aws.amazon.com/singlesignon/home?region=us-east-1
   ```
   - Click "Enable"
   - Create a user for yourself
   - Note your SSO user ID

2. **Update DataZone domain:**
   ```bash
   aws datazone update-domain \
     --identifier dzd-4znmzkk7waztbb \
     --single-sign-on '{"type":"IAM_IDC","userAssignment":"AUTOMATIC"}' \
     --region us-east-1
   ```

3. **Create user profile:**
   ```bash
   aws datazone create-user-profile \
     --domain-identifier dzd-4znmzkk7waztbb \
     --user-identifier <YOUR_SSO_USER_ID> \
     --user-type SSO \
     --region us-east-1
   ```

### Option 3: Test with Mock Data (Fastest)

Test the MCP server logic without AWS:

```bash
cd governed-truth-mcp/samples/tests
python test_scenarios.py --mock
```

## Recommendation

**For immediate testing**: Use Option 1 or 3 - the MCP server works without the DataZone portal.

**For production**: Set up IAM Identity Center (Option 2) to get full governance features.

## What You Can Do Now

The MCP server is fully functional for:
- ✅ Querying Glue tables via Athena
- ✅ Checking data quality scores
- ✅ Enforcing trust gates
- ✅ Returning structured data

The DataZone portal is only needed for:
- ❌ Visual asset browsing
- ❌ Subscription workflows
- ❌ Business glossary UI

Since you're using this as an MCP server (programmatic access), you don't need the portal!
