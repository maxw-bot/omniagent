"use client";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useAuth } from "@/lib/hooks/useAuth";
import { useRouter } from "next/navigation";
import { LogOut } from "lucide-react";

export default function SettingsPage() {
  const { logout } = useAuth();
  const router = useRouter();

  const handleLogout = () => {
    logout();
    router.push("/login");
  };

  return (
    <div className="h-full overflow-y-auto p-4 md:p-8">
      <div className="max-w-2xl mx-auto space-y-6">
        <div>
          <h1 className="text-2xl font-bold">设置</h1>
          <p className="text-muted-foreground">API Key 与服务配置</p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>API Key 管理</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-sm text-muted-foreground">
              模型 API Key 在服务端 <code className="bg-muted px-1 rounded">.env</code> 文件中配置。
              支持的模型：DeepSeek · OpenAI · Anthropic · Qwen
            </p>
            <div className="space-y-2">
              <p className="text-sm">
                <strong>DeepSeek</strong> — <a href="https://platform.deepseek.com/api_keys" target="_blank" className="text-primary underline">获取 API Key</a>
              </p>
              <p className="text-sm">
                <strong>OpenAI</strong> — <a href="https://platform.openai.com/api-keys" target="_blank" className="text-primary underline">获取 API Key</a>
              </p>
              <p className="text-sm">
                <strong>Anthropic</strong> — <a href="https://console.anthropic.com/" target="_blank" className="text-primary underline">获取 API Key</a>
              </p>
              <p className="text-sm">
                <strong>Qwen (阿里云)</strong> — <a href="https://dashscope.aliyun.com/" target="_blank" className="text-primary underline">获取 API Key</a>
              </p>
            </div>
          </CardContent>
        </Card>

        <Button variant="outline" onClick={handleLogout}>
          <LogOut className="mr-2 h-4 w-4" /> 退出登录
        </Button>
      </div>
    </div>
  );
}
