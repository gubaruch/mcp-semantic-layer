"use client";

import {
  useDefaultTool,
  useRenderToolCall,
  useFrontendTool,
  useCopilotAction,
} from "@copilotkit/react-core";
import { CopilotKitCSSProperties, CopilotSidebar } from "@copilotkit/react-ui";
import { useEffect, useState } from "react";
import { DefaultToolComponent } from "@/components/default-tool-ui";
import { WeatherCard } from "@/components/weather";
import { discoverAssets, validateAsset, getAssetMetadata } from "@/actions/semantic-layer";

export default function CopilotKitPage() {
  const [themeColor, setThemeColor] = useState("#6366f1");

  useEffect(() => {
    console.log(themeColor);
  }, [themeColor]);

  // Semantic Layer Actions
  useCopilotAction({
    name: "semantic_discover",
    description: "Discover data assets by business terms. Returns tables and documents with quality scores.",
    parameters: [
      {
        name: "search_query",
        type: "string",
        description: "Search query for finding assets",
        required: false,
      },
      {
        name: "glossary_terms",
        type: "string[]",
        description: "List of glossary terms to search for",
        required: false,
      },
    ],
    handler: async ({ search_query, glossary_terms }) => {
      const result = await discoverAssets(search_query, glossary_terms);
      return JSON.stringify(result, null, 2);
    },
  });

  useCopilotAction({
    name: "semantic_validate",
    description: "Validate if an asset meets quality thresholds (trust gate at 85%). Returns quality score and access status.",
    parameters: [
      {
        name: "asset_id",
        type: "string",
        description: "ID of the asset to validate",
        required: true,
      },
    ],
    handler: async ({ asset_id }) => {
      const result = await validateAsset(asset_id);
      return JSON.stringify(result, null, 2);
    },
  });

  useCopilotAction({
    name: "semantic_get_metadata",
    description: "Get complete metadata for an asset including columns, data types, and governance info.",
    parameters: [
      {
        name: "asset_id",
        type: "string",
        description: "ID of the asset to get metadata for",
        required: true,
      },
    ],
    handler: async ({ asset_id }) => {
      const result = await getAssetMetadata(asset_id);
      return JSON.stringify(result, null, 2);
    },
  });

  // Frontend Actions
  useFrontendTool({
    name: "set_theme_color",
    parameters: [
      {
        name: "theme_color",
        description: "The theme color to set. Make sure to pick nice colors.",
        required: true,
      },
    ],
    handler({ theme_color }) {
      setThemeColor(theme_color);
    },
  });

  return (
    <main
      style={
        { "--copilot-kit-primary-color": themeColor } as CopilotKitCSSProperties
      }
    >
      <CopilotSidebar
        clickOutsideToClose={false}
        defaultOpen={true}
        // Adds an initial message to the chat
        labels={{
          title: "MCP Semantic Layer Assistant",
          initial: "👋 Hi! I can help you discover and analyze governed data. Ask me about tables, quality scores, or relationships.",
        }}
        // Suggestions for guiding users
        suggestions={[
          {
            title: "Discover Data",
            message: "Find all customer-related tables and show their quality scores",
          },
          {
            title: "Check Quality",
            message: "Check if the orders table meets quality standards",
          },
          {
            title: "AI Metadata",
            message: "Generate AI descriptions for the products table columns",
          },
        ]}
      >
        {/* Wrapping your content in the sidebar pushes it to the side*/}
        <YourMainContent themeColor={themeColor} />
      </CopilotSidebar>
    </main>
  );
}

function YourMainContent({ themeColor }: { themeColor: string }) {
  //🪁 Generative UI: https://docs.copilotkit.ai/strands/generative-ui/backend-tools
  useRenderToolCall(
    {
      name: "get_weather",
      parameters: [
        {
          name: "location",
          description: "The location to get the weather for.",
          required: true,
        },
      ],
      render: (props) => (
        <WeatherCard themeColor={themeColor} location={props.args.location} />
      ),
    },
    [themeColor],
  );

  //🪁 Default Generative UI: https://docs.copilotkit.ai/strands/generative-ui/backend-tools
  useDefaultTool(
    {
      render: (props) => (
        <DefaultToolComponent themeColor={themeColor} {...props} />
      ),
    },
    [themeColor],
  );

  return (
    <div
      style={{ backgroundColor: themeColor }}
      className="h-screen flex justify-center items-center flex-col transition-colors duration-300"
    >
      <div className="bg-white/20 backdrop-blur-md p-8 rounded-2xl shadow-xl max-w-2xl w-full">
        <h1 className="text-4xl font-bold text-white mb-2 text-center">
          MCP Semantic Layer
        </h1>
        <p className="text-gray-200 text-center italic mb-6">
          Governed AI-enhanced access to your data 🛡️
        </p>
        <hr className="border-white/20 my-6" />
        <div className="flex flex-col gap-3">
          <div className="bg-white/15 p-4 rounded-xl text-white">
            <h3 className="font-semibold mb-2">✨ Features</h3>
            <ul className="text-sm space-y-1">
              <li>🔍 Discover data by business terms</li>
              <li>🛡️ Trust gate validation (85% threshold)</li>
              <li>🤖 AI-generated metadata</li>
              <li>🔗 Automatic relationship discovery</li>
              <li>📊 Query template generation</li>
            </ul>
          </div>
          <div className="bg-white/15 p-4 rounded-xl text-white">
            <h3 className="font-semibold mb-2">💬 Try asking:</h3>
            <ul className="text-sm space-y-1">
              <li>"Find all customer-related tables"</li>
              <li>"What metrics can you infer from orders?"</li>
              <li>"Show relationships between tables"</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
