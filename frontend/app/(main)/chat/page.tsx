"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";

export default function ChatIndexPage() {
  const router = useRouter();

  useEffect(() => {
    router.replace("/chat/new");
  }, [router]);

  return (
    <div className="flex items-center justify-center h-full">
      <p className="text-muted-foreground">加载中...</p>
    </div>
  );
}
