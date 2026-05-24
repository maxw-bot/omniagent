import { request } from "./client";
import type { ModelInfo } from "@/lib/types";

export async function getModels(): Promise<{ models: ModelInfo[] }> {
  return request("/api/v1/system/models");
}

export async function getHealth(): Promise<{
  status: string;
  version?: string;
}> {
  return request("/api/v1/system/health");
}
