import type { Metadata } from "next";
import { AiKeysPanel } from "@/components/ai/ai-keys-panel";

export const metadata: Metadata = {
  title: "AI Keys | DataExtraction Project",
  description: "Manage encrypted LLM provider keys, rotation, and daily token budgets.",
};

export default function AiKeysPage() {
  return <AiKeysPanel />;
}
