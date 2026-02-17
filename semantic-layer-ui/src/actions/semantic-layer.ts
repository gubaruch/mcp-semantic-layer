"use server";

const SEMANTIC_LAYER_URL = process.env.SEMANTIC_LAYER_URL || "http://localhost:5000";

export async function discoverAssets(searchQuery?: string, glossaryTerms?: string[]) {
  try {
    const response = await fetch(`${SEMANTIC_LAYER_URL}/discover`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        search_query: searchQuery,
        glossary_terms: glossaryTerms,
      }),
    });

    if (!response.ok) {
      throw new Error(`Discovery failed: ${response.statusText}`);
    }

    const result = await response.json();
    return {
      success: true,
      assets: result.assets?.slice(0, 5) || [],
      total_count: result.total_count || 0,
    };
  } catch (error) {
    return {
      success: false,
      error: error instanceof Error ? error.message : "Unknown error",
      assets: [],
      total_count: 0,
    };
  }
}

export async function validateAsset(assetId: string) {
  try {
    const response = await fetch(`${SEMANTIC_LAYER_URL}/validate/${assetId}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ operation: "read" }),
    });

    if (!response.ok) {
      throw new Error(`Validation failed: ${response.statusText}`);
    }

    const result = await response.json();
    return {
      success: true,
      ...result,
    };
  } catch (error) {
    return {
      success: false,
      error: error instanceof Error ? error.message : "Unknown error",
    };
  }
}

export async function getAssetMetadata(assetId: string) {
  try {
    const response = await fetch(`${SEMANTIC_LAYER_URL}/assets/${assetId}`, {
      method: "GET",
      headers: { "Content-Type": "application/json" },
    });

    if (!response.ok) {
      throw new Error(`Failed to get metadata: ${response.statusText}`);
    }

    const result = await response.json();
    return {
      success: true,
      asset: result.asset,
      quality_score: result.governance?.quality_score || 0,
    };
  } catch (error) {
    return {
      success: false,
      error: error instanceof Error ? error.message : "Unknown error",
    };
  }
}
