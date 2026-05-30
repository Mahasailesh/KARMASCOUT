"use client";

import { useState } from "react";
import { Lead } from "./LeadCard";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Textarea } from "@/components/ui/textarea";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
    Dialog,
    DialogContent,
    DialogHeader,
    DialogTitle,
} from "@/components/ui/dialog";
import {
    ExternalLink,
    Copy,
    Check,
    MessageSquare,
    Smile,
    Heart,
    HelpCircle,
    Clock,
    TrendingUp,
    X,
} from "lucide-react";
import { cn } from "@/lib/utils";

interface LeadDetailModalProps {
    lead: Lead | null;
    open: boolean;
    onOpenChange: (open: boolean) => void;
    onDismiss?: (id: string) => void;
    onAction?: (id: string) => void;
}

function getScoreColor(score: number): string {
    if (score >= 7) return "bg-score-high text-white";
    if (score >= 4) return "bg-score-medium text-black";
    return "bg-score-low text-white";
}

function timeAgo(dateString: string): string {
    const now = new Date();
    const date = new Date(dateString);
    const seconds = Math.floor((now.getTime() - date.getTime()) / 1000);

    if (seconds < 60) return "just now";
    if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
    if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
    return `${Math.floor(seconds / 86400)}d ago`;
}

export function LeadDetailModal({
    lead,
    open,
    onOpenChange,
    onDismiss,
    onAction,
}: LeadDetailModalProps) {
    const [selectedDraft, setSelectedDraft] = useState<string>("helpful");
    const [editedDraft, setEditedDraft] = useState<string>("");
    const [copied, setCopied] = useState(false);

    if (!lead) return null;

    const drafts = lead.draft_reply || {
        casual: "Hey! I've been in a similar situation. Have you checked out [product]? It might help with what you're describing.",
        helpful: "Great question! Based on your needs, here are a few things to consider:\n\n1. First, you might want to look at [solution A]\n2. Another option is [solution B]\n\nI've personally found [product] helpful for this exact use case. Happy to share more details if you're interested!",
        empathetic: "I totally feel your pain here. Dealing with [problem] can be really frustrating. I went through the same thing last year.\n\nWhat helped me was [product/solution]. It's not perfect, but it made a huge difference for my workflow. Hang in there! 💪",
    };

    const currentDraft = editedDraft || drafts[selectedDraft as keyof typeof drafts];

    const handleCopy = async () => {
        await navigator.clipboard.writeText(currentDraft);
        setCopied(true);
        setTimeout(() => setCopied(false), 2000);
    };

    const handleOpenReddit = () => {
        window.open(
            `https://www.reddit.com/r/${lead.subreddit}/comments/${lead.reddit_id}`,
            "_blank"
        );
        onAction?.(lead.id);
    };

    const handleDraftSelect = (draft: string) => {
        setSelectedDraft(draft);
        setEditedDraft("");
    };

    return (
        <Dialog open={open} onOpenChange={onOpenChange}>
            <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto glass-strong">
                <DialogHeader>
                    <div className="flex items-start justify-between gap-4">
                        <div className="flex-1 space-y-2">
                            <div className="flex items-center gap-2 flex-wrap">
                                <Badge variant="secondary" className="rounded-full">
                                    r/{lead.subreddit}
                                </Badge>
                                <Badge
                                    className={cn(
                                        "rounded-full",
                                        getScoreColor(lead.opportunity_score)
                                    )}
                                >
                                    <TrendingUp className="w-3 h-3 mr-1" />
                                    {lead.opportunity_score.toFixed(1)}
                                </Badge>
                                <span className="text-xs text-muted-foreground flex items-center gap-1">
                                    <Clock className="w-3 h-3" />
                                    {timeAgo(lead.created_at)}
                                </span>
                            </div>
                            <DialogTitle className="text-xl leading-tight">
                                {lead.title}
                            </DialogTitle>
                        </div>
                    </div>
                </DialogHeader>

                {/* Original Post Content */}
                <div className="bg-muted/50 rounded-xl p-4 space-y-2">
                    <p className="text-sm font-medium text-muted-foreground">Original Post</p>
                    <p className="text-sm whitespace-pre-wrap">
                        {lead.content || "No additional content in this post."}
                    </p>
                    {lead.author && (
                        <p className="text-xs text-muted-foreground">— u/{lead.author}</p>
                    )}
                </div>

                {/* Draft Replies */}
                <div className="space-y-4">
                    <div className="flex items-center gap-2">
                        <MessageSquare className="w-5 h-5 text-primary" />
                        <h3 className="font-semibold">AI-Generated Drafts</h3>
                    </div>

                    <Tabs value={selectedDraft} onValueChange={handleDraftSelect}>
                        <TabsList className="grid w-full grid-cols-3 rounded-xl bg-muted/50">
                            <TabsTrigger value="casual" className="rounded-lg gap-1.5">
                                <Smile className="w-4 h-4" />
                                <span className="hidden sm:inline">Casual</span>
                            </TabsTrigger>
                            <TabsTrigger value="helpful" className="rounded-lg gap-1.5">
                                <HelpCircle className="w-4 h-4" />
                                <span className="hidden sm:inline">Helpful</span>
                            </TabsTrigger>
                            <TabsTrigger value="empathetic" className="rounded-lg gap-1.5">
                                <Heart className="w-4 h-4" />
                                <span className="hidden sm:inline">Empathetic</span>
                            </TabsTrigger>
                        </TabsList>

                        <TabsContent value="casual" className="mt-4">
                            <Textarea
                                value={editedDraft || drafts.casual}
                                onChange={(e) => setEditedDraft(e.target.value)}
                                className="min-h-[150px] rounded-xl resize-none"
                                placeholder="Edit your casual reply..."
                            />
                        </TabsContent>
                        <TabsContent value="helpful" className="mt-4">
                            <Textarea
                                value={editedDraft || drafts.helpful}
                                onChange={(e) => setEditedDraft(e.target.value)}
                                className="min-h-[150px] rounded-xl resize-none"
                                placeholder="Edit your helpful reply..."
                            />
                        </TabsContent>
                        <TabsContent value="empathetic" className="mt-4">
                            <Textarea
                                value={editedDraft || drafts.empathetic}
                                onChange={(e) => setEditedDraft(e.target.value)}
                                className="min-h-[150px] rounded-xl resize-none"
                                placeholder="Edit your empathetic reply..."
                            />
                        </TabsContent>
                    </Tabs>

                    <p className="text-xs text-muted-foreground">
                        💡 Tip: Edit the draft above, then copy and paste it into Reddit.
                    </p>
                </div>

                {/* Actions */}
                <div className="flex items-center gap-3 pt-4 border-t">
                    <Button
                        variant="ghost"
                        className="text-destructive hover:bg-destructive/10 rounded-xl"
                        onClick={() => {
                            onDismiss?.(lead.id);
                            onOpenChange(false);
                        }}
                    >
                        <X className="w-4 h-4 mr-2" />
                        Dismiss
                    </Button>

                    <div className="flex-1" />

                    <Button
                        variant="outline"
                        className="rounded-xl"
                        onClick={handleCopy}
                    >
                        {copied ? (
                            <>
                                <Check className="w-4 h-4 mr-2 text-score-high" />
                                Copied!
                            </>
                        ) : (
                            <>
                                <Copy className="w-4 h-4 mr-2" />
                                Copy Draft
                            </>
                        )}
                    </Button>

                    <Button
                        className="rounded-xl gradient-primary text-white shadow-lg shadow-primary/25 hover:shadow-primary/40"
                        onClick={handleOpenReddit}
                    >
                        <ExternalLink className="w-4 h-4 mr-2" />
                        Open in Reddit
                    </Button>
                </div>
            </DialogContent>
        </Dialog>
    );
}
