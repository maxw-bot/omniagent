'use client';

import { useChatStore } from '@/lib/stores/chat-store';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';

const MODELS = [
  { key: 'auto', name: 'Auto (智能路由)', desc: '自动选择最优模型', cost: '最低', available: true },
  { key: 'deepseek', name: 'DeepSeek V3', desc: '编程 & 中文', cost: '$0.00014/1K', available: true },
  { key: 'gpt4o', name: 'GPT-4o', desc: '创意 & 多模态', cost: '$0.0025/1K', available: true },
  { key: 'claude', name: 'Claude', desc: '推理 & 长文', cost: '$0.003/1K', available: false },
  { key: 'qwen', name: 'Qwen3', desc: '中文 & 知识', cost: '$0.0008/1K', available: true },
];

export function ModelSelector() {
  const selectedModel = useChatStore((s) => s.selectedModel);
  const setModel = useChatStore((s) => s.setModel);

  return (
    <Select value={selectedModel} onValueChange={(v) => setModel(v || "auto")}>
      <SelectTrigger className="w-[200px]">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        {MODELS.map((m) => (
          <SelectItem key={m.key} value={m.key}>
            <div className="flex w-full items-center justify-between gap-2">
              <div className="flex items-center gap-2 min-w-0">
                <span
                  className={`inline-block h-2 w-2 rounded-full shrink-0 ${
                    m.available ? 'bg-green-500' : 'bg-red-500'
                  }`}
                />
                <span className="truncate">{m.name}</span>
              </div>
              <span className="text-xs text-muted-foreground shrink-0">{m.cost}</span>
            </div>
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  );
}
