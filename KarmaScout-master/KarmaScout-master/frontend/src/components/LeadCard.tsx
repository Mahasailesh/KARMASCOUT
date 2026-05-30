"use client";

import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
    MessageSquare,
    ExternalLink,
    Clock,
    TrendingUp,
    X,
    Eye
} from "lucide-react";
import { cn } from "@/lib/utils";

export interface Lead {
    id: string;
    reddit_id: string;
    title: string;
    content: string;
    subreddit: string;
    opportunity_score: number;
    author?: string;
    created_at: string;
    draft_reply?: {
        casual: string;
        helpful: string;
        empathetic: string;
    };
    status: "new" | "dismissed" | "actioned";
}

interface LeadCardProps {
    lead: Lead;
    onDismiss?: (id: string) => void;
    onView?: (lead: Lead) => void;
    className?: string;
    style?: React.CSSProperties;
}

function getScoreColor(score: number): string {
    if (score >= 7) return "bg-score-high text-white";
    if (score >= 4) return "bg-score-medium text-black";
    return "bg-score-low text-white";
}

function getScoreLabel(score: number): string {
    if (score >= 8) return "Hot 🔥";
    if (score >= 6) return "Good";
    if (score >= 4) return "Maybe";
    return "Low";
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

export function LeadCard({
    lead,
    onDismiss,
    onView,
    className,
    style
}: LeadCardProps) {
    return (
        <Card
            className={cn(
                "relative overflow-hidden card-hover cursor-pointer",
                "bg-card border-border/50",
                "p-5 space-y-4",
                className
            )}
            style={style}
            onClick={() => onView?.(lead)}
        >
            {/* Score Badge - Top Right */}
            <div className="absolute top-4 right-4">
                <Badge
                    className={cn(
                        "text-sm font-bold px-3 py-1 rounded-full shadow-lg",
                        getScoreColor(lead.opportunity_score)
                    )}
                >
                    <TrendingUp className="w-3.5 h-3.5 mr-1.5" />
                    {lead.opportunity_score.toFixed(1)} · {getScoreLabel(lead.opportunity_score)}
                </Badge>
            </div>

            {/* Subreddit & Time */}
            <div className="flex items-center gap-2 text-sm">
                <Badge variant="secondary" className="rounded-full font-medium">
                    r/{lead.subreddit}
                </Badge>
                <span className="text-muted-foreground flex items-center gap-1">
                    <Clock className="w-3 h-3" />
                    {timeAgo(lead.created_at)}
                </span>
            </div>

            {/* Title */}
            <h3 className="font-semibold text-lg leading-tight line-clamp-2 pr-20">
                {lead.title}
            </h3>

            {/* Content Preview */}
            <p className="text-muted-foreground text-sm line-clamp-3">
                {lead.content || "No additional content..."}
            </p>

            {/* Author */}
            {lead.author && (
                <p className="text-xs text-muted-foreground">
                    Posted by u/{lead.author}
                </p>
            )}

            {/* Action Buttons */}
            <div className="flex items-center gap-2 pt-2">
                <Button
                    variant="ghost"
                    size="sm"
                    className="text-destructive hover:bg-destructive/10 rounded-xl"
                    onClick={(e) => {
                        e.stopPropagation();
                        onDismiss?.(lead.id);
                    }}
                >
                    <X className="w-4 h-4 mr-1.5" />
                    Dismiss
                </Button>

                <Button
                    variant="secondary"
                    size="sm"
                    className="rounded-xl"
                    onClick={(e) => {
                        e.stopPropagation();
                        onView?.(lead);
                    }}
                >
                    <Eye className="w-4 h-4 mr-1.5" />
                    View & Reply
                </Button>

                <Button
                    variant="ghost"
                    size="sm"
                    className="ml-auto rounded-xl text-muted-foreground"
                    onClick={(e) => {
                        e.stopPropagation();
                        window.open(`https://www.reddit.com/r/${lead.subreddit}/comments/${lead.reddit_id}`, "_blank");
                    }}
                >
                    <ExternalLink className="w-4 h-4 mr-1.5" />
                    Reddit
                </Button>
            </div>

            {/* Draft indicator */}
            {lead.draft_reply && (
                <div className="absolute bottom-4 right-4">
                    <Badge variant="outline" className="text-xs bg-primary/10 border-primary/20">
                        <MessageSquare className="w-3 h-3 mr-1" />
                        Draft ready
                    </Badge>
                </div>
            )}
        </Card>
    );
}
