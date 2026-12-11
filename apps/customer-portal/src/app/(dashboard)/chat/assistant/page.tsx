import type { Metadata } from "next";
import { ConversationalWorkspace } from "@/components/chat/conversational-workspace";

export const metadata: Metadata = {
  title: "DE AI Assistant | DataExtraction Enterprise",
  description:
    "Multi-turn conversational B2B intelligence assistant with live SSE streaming and automated enrichment.",
};

export default function ChatAssistantPage() {
  return <ConversationalWorkspace />;
}
