"use client";

import { useState } from "react";
import { LeadCard, Lead } from "./LeadCard";
import { Button } from "@/components/ui/button";
import { RefreshCw, Inbox } from "lucide-react";
import { cn } from "@/lib/utils";

interface LeadCardStackProps {
    leads: Lead[];
    onDismiss?: (id: string) => void;
    onView?: (lead: Lead) => void;
    onRefresh?: () => void;
    isLoading?: boolean;
}

export function LeadCardStack({
    leads,
    onDismiss,
    onView,
    onRefresh,
    isLoading = false,
}: LeadCardStackProps) {
    const [dismissedIds, setDismissedIds] = useState<Set<string>>(new Set());

    const handleDismiss = (id: string) => {
        setDismissedIds((prev) => new Set([...prev, id]));
        onDismiss?.(id);
    };

    const visibleLeads = leads.filter((lead) => !dismissedIds.has(lead.id));

    if (visibleLeads.length === 0) {
        return (
            <div className="flex flex-col items-center justify-center py-20 px-4">
                <div className="w-20 h-20 rounded-full bg-muted flex items-center justify-center mb-6">
                    <Inbox className="w-10 h-10 text-muted-foreground" />
                </div>
                <h3 className="text-xl font-semibold mb-2">All caught up!</h3>
                <p className="text-muted-foreground text-center max-w-sm mb-6">
                    No new leads right now. Check back later or refresh to see if there&apos;s anything new.
                </p>
                <Button
                    onClick={onRefresh}
                    disabled={isLoading}
                    className="rounded-xl gradient-primary text-white shadow-lg shadow-primary/20 hover:shadow-primary/40"
                >
                    <RefreshCw className={cn("w-4 h-4 mr-2", isLoading && "animate-spin")} />
                    Refresh Leads
                </Button>
            </div>
        );
    }

    return (
        <div className="space-y-4">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <h2 className="text-2xl font-bold">
                        Your Leads
                        <span className="ml-2 text-sm font-normal text-muted-foreground">
                            ({visibleLeads.length} new)
                        </span>
                    </h2>
                    <p className="text-muted-foreground text-sm mt-1">
                        Review and engage with high-intent Reddit discussions
                    </p>
                </div>
                <Button
                    variant="outline"
                    onClick={onRefresh}
                    disabled={isLoading}
                    className="rounded-xl"
                >
                    <RefreshCw className={cn("w-4 h-4 mr-2", isLoading && "animate-spin")} />
                    Refresh
                </Button>
            </div>

            {/* Card Grid */}
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                {visibleLeads.map((lead, index) => (
                    <LeadCard
                        key={lead.id}
                        lead={lead}
                        onDismiss={handleDismiss}
                        onView={onView}
                        className="animate-in fade-in-0 slide-in-from-bottom-4"
                        style={{ animationDelay: `${index * 50}ms` }}
                    />
                ))}
            </div>
        </div>
    );
}
