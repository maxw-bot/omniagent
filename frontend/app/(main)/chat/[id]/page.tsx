"use client";

import { useParams } from "next/navigation";
import { ChatContainer } from "@/components/chat/ChatContainer";

export default function ChatPage() {
  const params = useParams();
  const conversationId = params.id as string;

  if (conversationId === "new") {
    return <ChatContainer />;
  }

  return <ChatContainer conversationId={conversationId} />;
}
