"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import {
    Zap,
    ArrowRight,
    ArrowLeft,
    Plus,
    X,
    Home,
    Search,
    MessageCircle,
    Star,
    Share2,
    Check,
} from "lucide-react";
import { cn } from "@/lib/utils";

interface OnboardingData {
    productName: string;
    productDescription: string;
    keywords: string[];
    competitors: string[];
    subreddits: string[];
}

interface OnboardingWizardProps {
    onComplete?: (data: OnboardingData) => void;
}

const STEPS = [
    { id: "product", title: "Your Product", icon: Home },
    { id: "keywords", title: "Keywords", icon: Search },
    { id: "competitors", title: "Competitors", icon: MessageCircle },
    { id: "subreddits", title: "Subreddits", icon: Star },
    { id: "connect", title: "Connect Reddit", icon: Share2 },
];

const SUGGESTED_SUBREDDITS = [
    "SaaS", "startups", "Entrepreneur", "smallbusiness",
    "marketing", "productivity", "webdev", "programming",
];

export function OnboardingWizard({ onComplete }: OnboardingWizardProps) {
    const [currentStep, setCurrentStep] = useState(0);
    const [data, setData] = useState<OnboardingData>({
        productName: "",
        productDescription: "",
        keywords: [],
        competitors: [],
        subreddits: [],
    });
    const [inputValue, setInputValue] = useState("");

    const progress = ((currentStep + 1) / STEPS.length) * 100;

    const handleAddItem = (field: "keywords" | "competitors" | "subreddits") => {
        if (inputValue.trim()) {
            const cleanValue = field === "subreddits"
                ? inputValue.replace(/^r\//, "").trim()
                : inputValue.trim();

            if (!data[field].includes(cleanValue)) {
                setData((prev) => ({
                    ...prev,
                    [field]: [...prev[field], cleanValue],
                }));
            }
            setInputValue("");
        }
    };

    const handleRemoveItem = (field: "keywords" | "competitors" | "subreddits", item: string) => {
        setData((prev) => ({
            ...prev,
            [field]: prev[field].filter((i) => i !== item),
        }));
    };

    const handleKeyDown = (e: React.KeyboardEvent, field: "keywords" | "competitors" | "subreddits") => {
        if (e.key === "Enter") {
            e.preventDefault();
            handleAddItem(field);
        }
    };

    const canProceed = () => {
        switch (currentStep) {
            case 0:
                return data.productName.trim().length > 0;
            case 1:
                return data.keywords.length > 0;
            case 2:
                return true; // Competitors optional
            case 3:
                return data.subreddits.length > 0;
            case 4:
                return true; // Reddit connection is external, allow proceeding
            default:
                return false;
        }
    };

    const handleNext = () => {
        if (currentStep < STEPS.length - 1) {
            setCurrentStep((prev) => prev + 1);
            setInputValue("");
        } else {
            onComplete?.(data);
        }
    };

    const handleBack = () => {
        if (currentStep > 0) {
            setCurrentStep((prev) => prev - 1);
            setInputValue("");
        }
    };

    return (
        <div className="min-h-screen flex items-center justify-center p-4 bg-gradient-to-br from-background via-background to-accent/20">
            <Card className="w-full max-w-lg glass-strong border-border/50 shadow-2xl">
                <CardContent className="p-8">
                    {/* Header */}
                    <div className="text-center mb-8">
                        <div className="w-14 h-14 mx-auto mb-4 rounded-2xl gradient-primary flex items-center justify-center shadow-lg shadow-primary/30">
                            <Zap className="w-7 h-7 text-white" />
                        </div>
                        <h1 className="text-2xl font-bold mb-1">
                            Setup Karma<span className="gradient-text">Scout</span>
                        </h1>
                        <p className="text-muted-foreground text-sm">
                            Let&apos;s configure your lead hunting preferences
                        </p>
                    </div>

                    {/* Progress */}
                    <div className="mb-8">
                        <div className="flex justify-between text-xs text-muted-foreground mb-2">
                            <span>Step {currentStep + 1} of {STEPS.length}</span>
                            <span>{STEPS[currentStep].title}</span>
                        </div>
                        <Progress value={progress} className="h-2" />
                    </div>

                    {/* Step indicator */}
                    <div className="flex justify-center gap-2 mb-8">
                        {STEPS.map((step, index) => {
                            const Icon = step.icon;
                            const isActive = index === currentStep;
                            const isComplete = index < currentStep;

                            return (
                                <div
                                    key={step.id}
                                    className={cn(
                                        "w-10 h-10 rounded-xl flex items-center justify-center transition-all",
                                        isActive && "gradient-primary text-white shadow-lg shadow-primary/30",
                                        isComplete && "bg-score-high text-white",
                                        !isActive && !isComplete && "bg-muted text-muted-foreground"
                                    )}
                                >
                                    {isComplete ? (
                                        <Check className="w-5 h-5" />
                                    ) : (
                                        <Icon className="w-5 h-5" />
                                    )}
                                </div>
                            );
                        })}
                    </div>

                    {/* Step Content */}
                    <div className="space-y-6 min-h-[200px]">
                        {currentStep === 0 && (
                            <div className="space-y-4 animate-in fade-in-0 slide-in-from-right-4">
                                <div>
                                    <label className="text-sm font-medium mb-2 block">
                                        Product Name <span className="text-destructive">*</span>
                                    </label>
                                    <Input
                                        value={data.productName}
                                        onChange={(e) => setData((prev) => ({ ...prev, productName: e.target.value }))}
                                        placeholder="e.g., TaskFlow, BudgetBuddy"
                                        className="rounded-xl"
                                    />
                                </div>
                                <div>
                                    <label className="text-sm font-medium mb-2 block">
                                        Brief Description
                                    </label>
                                    <Input
                                        value={data.productDescription}
                                        onChange={(e) => setData((prev) => ({ ...prev, productDescription: e.target.value }))}
                                        placeholder="e.g., A project management tool for remote teams"
                                        className="rounded-xl"
                                    />
                                </div>
                            </div>
                        )}

                        {currentStep === 1 && (
                            <div className="space-y-4 animate-in fade-in-0 slide-in-from-right-4">
                                <div>
                                    <label className="text-sm font-medium mb-2 block">
                                        Pain Point Keywords <span className="text-destructive">*</span>
                                    </label>
                                    <p className="text-xs text-muted-foreground mb-3">
                                        What problems does your product solve? Add keywords people use.
                                    </p>
                                    <div className="flex gap-2">
                                        <Input
                                            value={inputValue}
                                            onChange={(e) => setInputValue(e.target.value)}
                                            onKeyDown={(e) => handleKeyDown(e, "keywords")}
                                            placeholder="e.g., hate Jira, need better tool"
                                            className="rounded-xl"
                                        />
                                        <Button
                                            variant="secondary"
                                            className="rounded-xl shrink-0"
                                            onClick={() => handleAddItem("keywords")}
                                        >
                                            <Plus className="w-4 h-4" />
                                        </Button>
                                    </div>
                                </div>
                                <div className="flex flex-wrap gap-2">
                                    {data.keywords.map((keyword) => (
                                        <Badge
                                            key={keyword}
                                            variant="secondary"
                                            className="rounded-full pr-1.5 py-1"
                                        >
                                            {keyword}
                                            <button
                                                onClick={() => handleRemoveItem("keywords", keyword)}
                                                className="ml-2 hover:text-destructive"
                                            >
                                                <X className="w-3 h-3" />
                                            </button>
                                        </Badge>
                                    ))}
                                </div>
                            </div>
                        )}

                        {currentStep === 2 && (
                            <div className="space-y-4 animate-in fade-in-0 slide-in-from-right-4">
                                <div>
                                    <label className="text-sm font-medium mb-2 block">
                                        Competitors (Optional)
                                    </label>
                                    <p className="text-xs text-muted-foreground mb-3">
                                        We&apos;ll flag posts mentioning these competitors.
                                    </p>
                                    <div className="flex gap-2">
                                        <Input
                                            value={inputValue}
                                            onChange={(e) => setInputValue(e.target.value)}
                                            onKeyDown={(e) => handleKeyDown(e, "competitors")}
                                            placeholder="e.g., Asana, Trello, Monday"
                                            className="rounded-xl"
                                        />
                                        <Button
                                            variant="secondary"
                                            className="rounded-xl shrink-0"
                                            onClick={() => handleAddItem("competitors")}
                                        >
                                            <Plus className="w-4 h-4" />
                                        </Button>
                                    </div>
                                </div>
                                <div className="flex flex-wrap gap-2">
                                    {data.competitors.map((competitor) => (
                                        <Badge
                                            key={competitor}
                                            variant="secondary"
                                            className="rounded-full pr-1.5 py-1"
                                        >
                                            {competitor}
                                            <button
                                                onClick={() => handleRemoveItem("competitors", competitor)}
                                                className="ml-2 hover:text-destructive"
                                            >
                                                <X className="w-3 h-3" />
                                            </button>
                                        </Badge>
                                    ))}
                                </div>
                            </div>
                        )}

                        {currentStep === 3 && (
                            <div className="space-y-4 animate-in fade-in-0 slide-in-from-right-4">
                                <div>
                                    <label className="text-sm font-medium mb-2 block">
                                        Target Subreddits <span className="text-destructive">*</span>
                                    </label>
                                    <div className="flex gap-2">
                                        <Input
                                            value={inputValue}
                                            onChange={(e) => setInputValue(e.target.value)}
                                            onKeyDown={(e) => handleKeyDown(e, "subreddits")}
                                            placeholder="e.g., r/startups, r/SaaS"
                                            className="rounded-xl"
                                        />
                                        <Button
                                            variant="secondary"
                                            className="rounded-xl shrink-0"
                                            onClick={() => handleAddItem("subreddits")}
                                        >
                                            <Plus className="w-4 h-4" />
                                        </Button>
                                    </div>
                                </div>

                                {/* Suggestions */}
                                <div>
                                    <p className="text-xs text-muted-foreground mb-2">Suggested:</p>
                                    <div className="flex flex-wrap gap-2">
                                        {SUGGESTED_SUBREDDITS.filter(
                                            (s) => !data.subreddits.includes(s)
                                        ).map((subreddit) => (
                                            <Badge
                                                key={subreddit}
                                                variant="outline"
                                                className="rounded-full cursor-pointer hover:bg-accent"
                                                onClick={() =>
                                                    setData((prev) => ({
                                                        ...prev,
                                                        subreddits: [...prev.subreddits, subreddit],
                                                    }))
                                                }
                                            >
                                                <Plus className="w-3 h-3 mr-1" />
                                                r/{subreddit}
                                            </Badge>
                                        ))}
                                    </div>
                                </div>

                                {/* Selected */}
                                <div className="flex flex-wrap gap-2">
                                    {data.subreddits.map((subreddit) => (
                                        <Badge
                                            key={subreddit}
                                            variant="secondary"
                                            className="rounded-full pr-1.5 py-1"
                                        >
                                            r/{subreddit}
                                            <button
                                                onClick={() => handleRemoveItem("subreddits", subreddit)}
                                                className="ml-2 hover:text-destructive"
                                            >
                                                <X className="w-3 h-3" />
                                            </button>
                                        </Badge>
                                    ))}
                                </div>
                            </div>
                        )}

                        {currentStep === 4 && (
                            <div className="space-y-6 animate-in fade-in-0 slide-in-from-right-4 text-center py-4">
                                <div className="w-16 h-16 mx-auto bg-[#FF4500]/10 rounded-full flex items-center justify-center mb-4">
                                    <Share2 className="w-8 h-8 text-[#FF4500]" />
                                </div>
                                <h3 className="text-xl font-semibold">Connect Your Reddit Account</h3>
                                <p className="text-sm text-muted-foreground mx-auto max-w-sm">
                                    KarmaScout uses a tri-hybrid architecture. We monitor your subreddits 24/7 via RSS, but we need your Reddit authorization to analyze heavy threads without rate limits.
                                </p>

                                <div className="bg-accent/50 rounded-xl p-4 text-left my-6 border border-border">
                                    <h4 className="font-medium flex items-center mb-2">
                                        <Check className="w-4 h-4 mr-2 text-green-500" />
                                        How it works
                                    </h4>
                                    <ul className="text-sm text-muted-foreground space-y-2 list-disc list-inside">
                                        <li>You will be redirected to Reddit to approve read-only access.</li>
                                        <li>Our backend securely stores your token in the local database.</li>
                                        <li>Background pollers will use this token seamlessly.</li>
                                        <li>No passwords are ever shared with us.</li>
                                    </ul>
                                </div>

                                <Button
                                    className="w-full rounded-xl bg-[#FF4500] hover:bg-[#FF4500]/90 text-white font-medium shadow-lg shadow-[#FF4500]/25"
                                    onClick={(e) => {
                                        e.preventDefault();
                                        window.location.href = "http://localhost:8000/api/auth/login/reddit";
                                    }}
                                >
                                    <Share2 className="w-4 h-4 mr-2" />
                                    Authorize with Reddit
                                </Button>

                                <p className="text-xs text-muted-foreground mt-4">
                                    *You only need to do this once.
                                </p>
                            </div>
                        )}
                    </div>

                    {/* Navigation */}
                    <div className="flex items-center justify-between mt-8 pt-6 border-t">
                        <Button
                            variant="ghost"
                            onClick={handleBack}
                            disabled={currentStep === 0}
                            className="rounded-xl"
                        >
                            <ArrowLeft className="w-4 h-4 mr-2" />
                            Back
                        </Button>

                        <Button
                            onClick={handleNext}
                            disabled={!canProceed()}
                            className="rounded-xl gradient-primary text-white shadow-lg shadow-primary/25 hover:shadow-primary/40"
                        >
                            {currentStep === STEPS.length - 1 ? (
                                <>
                                    <Star className="w-4 h-4 mr-2" />
                                    Start Hunting
                                </>
                            ) : (
                                <>
                                    Next
                                    <ArrowRight className="w-4 h-4 ml-2" />
                                </>
                            )}
                        </Button>
                    </div>
                </CardContent>
            </Card>
        </div>
    );
}
