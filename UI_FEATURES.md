# Agent Flow UI - Visual Features

## 🎨 Enhanced Architecture Visualization

The new UI includes a **live architecture diagram** that shows exactly which AWS services and components are active during each step of the workflow.

## Key Visual Features

### 1. **Live Architecture Diagram**

At the top of the UI, you'll see a complete system architecture with:

```
┌─────────────────────────────────────────────────────────┐
│              🤖 AI Agent (Claude/Bedrock)               │
└─────────────────────────────────────────────────────────┘
                           ↓
┌──────────────────────┐         ┌──────────────────────┐
│  🔒 Semantic Layer   │   ↔     │  ⚡ AWS Data         │
│  MCP Server          │         │  Processing          │
└──────────────────────┘         └──────────────────────┘
                           ↓
┌────────┐  ┌────────┐  ┌────────┐  ┌────────┐
│📊 DZ   │  │🔧 Glue │  │⚡Athena│  │🗄️ S3  │
└────────┘  └────────┘  └────────┘  └────────┘
```

### 2. **Glowing Component Animations**

As the workflow executes, components **glow and pulse** to show which services are active:

- **Step 1 (Agent Analyzes)**: 🤖 AI Agent glows
- **Step 2 (Discover Assets)**: 🤖 Agent → 🔒 Semantic Layer → 📊 DataZone glow
- **Step 3 (Agent Selects)**: 🤖 AI Agent glows
- **Step 4 (Trust Gate)**: 🤖 Agent → 🔒 Semantic Layer → 🔧 Glue glow
- **Step 5 (SQL Template)**: 🤖 Agent → 🔒 Semantic Layer → 🔧 Glue glow
- **Step 6 (Execute Query)**: ⚡ AWS Data Processing → ⚡ Athena → 🗄️ S3 glow
- **Step 7 (Combine Context)**: 🤖 Agent → 🔒 Semantic Layer glow
- **Step 8 (Return Results)**: 🤖 AI Agent glows

### 3. **Visual States**

Each component has three visual states:

#### Inactive (Default)
- Gray border
- Faded icon (60% opacity)
- Light gray background

#### Active (Processing)
- **Orange border** (#FF9900 - AWS Orange)
- **Glowing icon** with pulse animation
- Light orange background
- **Box shadow** with orange glow
- **Scale up** slightly (1.05x)

#### Success (Completed)
- Green border
- Full opacity icon
- Light green background

### 4. **Animated Arrows**

Arrows between layers pulse when data flows:
- Gray when inactive
- **Orange and pulsing** when active
- Shows direction of data flow

### 5. **Component Details**

Each component shows:
- **Icon**: Visual representation (emoji-based for now)
- **Name**: Service name (e.g., "DataZone", "Glue", "Athena")
- **Description**: What it does (e.g., "Business Catalog", "Data Quality")

### 6. **AWS Color Scheme**

The UI uses official AWS colors:
- **AWS Orange** (#FF9900): Primary actions, active states
- **AWS Dark** (#232F3E): Headers, text
- **Service Colors**:
  - DataZone: Orange gradient
  - Glue: Purple gradient
  - Athena: Orange gradient
  - S3: Green gradient

## Workflow Visualization

### Example: "Show me customer revenue data"

**Step 1**: 🤖 **AI Agent** glows
- Agent analyzes the question
- Identifies need for customer data

**Step 2**: 🤖 → 🔒 → 📊 glow together
- Agent calls Semantic Layer
- Semantic Layer searches DataZone catalog
- Returns: customers_good (0.95), customers_bad (0.62)

**Step 3**: 🤖 **AI Agent** glows
- Agent selects customers_good (highest quality)

**Step 4**: 🤖 → 🔒 → 🔧 glow together
- Agent calls Semantic Layer for validation
- Semantic Layer checks Glue Data Quality
- **Trust Gate PASSED** (0.95 ≥ 0.85)

**Step 5**: 🤖 → 🔒 → 🔧 glow together
- Agent requests SQL template
- Semantic Layer generates query from Glue schema
- Returns: `SELECT ... FROM customers_good LIMIT 100`

**Step 6**: ⚡ → ⚡ → 🗄️ glow together
- AWS Data Processing executes query
- Athena runs SQL on S3 data
- Returns: 50 rows of customer data

**Step 7**: 🤖 → 🔒 glow together
- Agent combines query results with business context
- Adds: descriptions, glossary terms, quality scores

**Step 8**: 🤖 **AI Agent** glows
- Agent returns governed results to user
- Includes data + business context + quality validation

## Trust Gate Visualization

When Trust Gate **BLOCKS** low-quality data:

**Step 4**: 🤖 → 🔒 → 🔧 turn **RED**
- Border becomes red
- Background becomes light red
- Shows failed quality rules
- Displays corrective action

The workflow **STOPS** here - no query execution happens!

## Technical Implementation

### Component Mapping

```javascript
const componentMap = {
    1: ['comp-agent'],  // Agent only
    2: ['comp-agent', 'comp-semantic', 'comp-datazone', 'arrow-1'],
    3: ['comp-agent'],
    4: ['comp-agent', 'comp-semantic', 'comp-glue', 'arrow-1'],
    5: ['comp-agent', 'comp-semantic', 'comp-glue', 'arrow-1'],
    6: ['comp-athena-exec', 'comp-athena', 'comp-s3', 'arrow-2'],
    7: ['comp-agent', 'comp-semantic'],
    8: ['comp-agent']
};
```

### Animation CSS

```css
@keyframes pulse {
    0%, 100% {
        transform: scale(1);
        filter: drop-shadow(0 0 5px rgba(255, 153, 0, 0.5));
    }
    50% {
        transform: scale(1.1);
        filter: drop-shadow(0 0 20px rgba(255, 153, 0, 0.8));
    }
}

.arch-component.active {
    border-color: #FF9900;
    background: #fff8e6;
    box-shadow: 0 0 30px rgba(255, 153, 0, 0.5);
    transform: scale(1.05);
}

.arch-component.active .component-icon {
    animation: pulse 1.5s ease-in-out infinite;
}
```

## Benefits

### 1. **Visual Understanding**
- See exactly which services are involved
- Understand the separation of concerns
- Watch data flow through the system

### 2. **Educational**
- Learn AWS service interactions
- Understand semantic layer pattern
- See Trust Gate in action

### 3. **Debugging**
- Identify where workflow stops
- See which service is processing
- Understand component relationships

### 4. **Demo-Ready**
- Professional visualization
- Clear service boundaries
- Engaging animations

## Future Enhancements

### Real AWS Service Logos
Replace emoji icons with actual AWS service logos:
- Download official AWS Architecture Icons
- Use SVG format for crisp rendering
- Maintain AWS brand guidelines

### Data Flow Animation
Add animated lines showing data flowing between components:
- Particles moving along arrows
- Color-coded by data type (metadata vs query results)
- Speed indicates processing time

### Performance Metrics
Show timing for each component:
- DataZone search: 150ms
- Glue quality check: 80ms
- Athena query: 2.3s
- Total time: 3.2s

### Interactive Components
Click components to see details:
- API calls made
- Response payloads
- Configuration used
- Error logs (if any)

### Multi-Path Visualization
Show alternative paths:
- Trust Gate PASS → Query execution
- Trust Gate BLOCK → Alternative data search
- No data found → Suggest data onboarding

## Try It Now!

1. Open http://localhost:5002
2. Enter a question or click a sample
3. Click "🚀 Execute Agent Flow"
4. **Watch the architecture diagram light up** as each component processes
5. See the Trust Gate block low-quality data
6. Observe the complete governed workflow

The glowing components make it crystal clear which AWS services are involved at each step!
