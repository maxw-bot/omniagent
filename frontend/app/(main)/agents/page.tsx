"use client";

import { useState, useRef, useCallback } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Loader2, CheckCircle2, Circle, ArrowRight, Code, FileText } from "lucide-react";
import { runResearchPipeline, runCodePipeline } from "@/lib/api/agents";

interface StepState {
  status: "pending" | "running" | "completed";
  content: string;
  label: string;
}

const RESEARCH_STEPS = [
  { key: "research", label: "ResearchAgent — 信息检索与分析" },
  { key: "writing", label: "WritingAgent — 撰写文章" },
  { key: "review", label: "ReviewAgent — 审核质量" },
];

const CODE_STEPS = [
  { key: "code_gen", label: "CodeAgent — 生成代码" },
  { key: "code_review", label: "CodeAgent — 审查代码" },
];

export default function AgentsPage() {
  const [mode, setMode] = useState<"research" | "code">("research");
  const [topic, setTopic] = useState("");
  const [requirement, setRequirement] = useState("");
  const [depth, setDepth] = useState("medium");
  const [language, setLanguage] = useState("python");
  const [isRunning, setIsRunning] = useState(false);
  const [steps, setSteps] = useState<Record<string, StepState>>({});
  const controllerRef = useRef<AbortController | null>(null);

  const resetSteps = useCallback(() => {
    const stepsDef = mode === "research" ? RESEARCH_STEPS : CODE_STEPS;
    const init: Record<string, StepState> = {};
    stepsDef.forEach((s) => { init[s.key] = { status: "pending", content: "", label: s.label }; });
    setSteps(init);
  }, [mode]);

  const handleRun = async () => {
    if (mode === "research" && !topic.trim()) return;
    if (mode === "code" && !requirement.trim()) return;

    resetSteps();
    setIsRunning(true);

    const updateStep = (key: string, update: Partial<StepState>) => {
      setSteps((prev) => ({ ...prev, [key]: { ...prev[key], ...update } }));
    };

    const onEvent = (event: string, data: any) => {
      if (event === "step_start") {
        updateStep(data.step, { status: "running" });
      } else if (event === "delta" && data.step) {
        setSteps((prev) => ({
          ...prev,
          [data.step]: { ...prev[data.step], content: prev[data.step].content + data.content },
        }));
      } else if (event === "step_complete") {
        updateStep(data.step, { status: "completed" });
      } else if (event === "pipeline_complete") {
        setIsRunning(false);
      }
    };

    const onError = (err: Error) => {
      console.error(err);
      setIsRunning(false);
    };

    if (mode === "research") {
      controllerRef.current = await runResearchPipeline(
        { topic, depth, writing_style: "专业" },
        onEvent,
        onError
      );
    } else {
      controllerRef.current = await runCodePipeline(
        { requirement, language },
        onEvent,
        onError
      );
    }
  };

  const handleStop = () => {
    controllerRef.current?.abort();
    setIsRunning(false);
  };

  const currentSteps = mode === "research" ? RESEARCH_STEPS : CODE_STEPS;

  return (
    <div className="h-full overflow-y-auto p-4 md:p-8">
      <div className="max-w-4xl mx-auto space-y-6">
        <div>
          <h1 className="text-2xl font-bold">Agent 流水线</h1>
          <p className="text-muted-foreground">多 Agent 协作完成复杂任务</p>
        </div>

        {/* Mode Tabs */}
        <div className="flex gap-2">
          <Button variant={mode === "research" ? "default" : "outline"} onClick={() => { setMode("research"); resetSteps(); }}>
            <FileText className="mr-2 h-4 w-4" /> Research 流水线
          </Button>
          <Button variant={mode === "code" ? "default" : "outline"} onClick={() => { setMode("code"); resetSteps(); }}>
            <Code className="mr-2 h-4 w-4" /> Code 流水线
          </Button>
        </div>

        {/* Input Area */}
        <Card>
          <CardContent className="pt-6 space-y-4">
            {mode === "research" ? (
              <>
                <div>
                  <label className="text-sm font-medium">研究主题</label>
                  <Input
                    placeholder="输入你想研究的主题..."
                    value={topic}
                    onChange={(e) => setTopic(e.target.value)}
                    disabled={isRunning}
                  />
                </div>
                <div className="flex gap-4">
                  <div className="flex-1">
                    <label className="text-sm font-medium">研究深度</label>
                    <Select value={depth} onValueChange={(v) => setDepth(v || "medium")}>
                      <SelectTrigger><SelectValue /></SelectTrigger>
                      <SelectContent>
                        <SelectItem value="low">浅度</SelectItem>
                        <SelectItem value="medium">中度</SelectItem>
                        <SelectItem value="high">深度</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>
              </>
            ) : (
              <>
                <div>
                  <label className="text-sm font-medium">代码需求</label>
                  <Textarea
                    placeholder="描述你想要生成的代码..."
                    value={requirement}
                    onChange={(e) => setRequirement(e.target.value)}
                    disabled={isRunning}
                    rows={4}
                  />
                </div>
                <div>
                  <label className="text-sm font-medium">编程语言</label>
                  <Select value={language} onValueChange={(v) => setLanguage(v || "python")}>
                    <SelectTrigger className="w-40"><SelectValue /></SelectTrigger>
                    <SelectContent>
                      <SelectItem value="python">Python</SelectItem>
                      <SelectItem value="javascript">JavaScript</SelectItem>
                      <SelectItem value="typescript">TypeScript</SelectItem>
                      <SelectItem value="go">Go</SelectItem>
                      <SelectItem value="rust">Rust</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </>
            )}

            <div className="flex gap-2">
              {!isRunning ? (
                <Button onClick={handleRun}>
                  <ArrowRight className="mr-2 h-4 w-4" /> 启动流水线
                </Button>
              ) : (
                <Button variant="destructive" onClick={handleStop}>
                  停止
                </Button>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Pipeline Steps */}
        {Object.keys(steps).length > 0 && (
          <div className="space-y-4">
            {currentSteps.map((step) => (
              <Card key={step.key}>
                <CardHeader className="pb-2">
                  <div className="flex items-center gap-2">
                    {steps[step.key]?.status === "completed" ? (
                      <CheckCircle2 className="h-5 w-5 text-green-500" />
                    ) : steps[step.key]?.status === "running" ? (
                      <Loader2 className="h-5 w-5 animate-spin text-blue-500" />
                    ) : (
                      <Circle className="h-5 w-5 text-muted-foreground" />
                    )}
                    <CardTitle className="text-base">{step.label}</CardTitle>
                  </div>
                </CardHeader>
                {steps[step.key]?.content && (
                  <CardContent>
                    <pre className="whitespace-pre-wrap text-sm text-muted-foreground max-h-80 overflow-y-auto bg-muted/50 p-3 rounded-md">
                      {steps[step.key].content}
                    </pre>
                  </CardContent>
                )}
              </Card>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
