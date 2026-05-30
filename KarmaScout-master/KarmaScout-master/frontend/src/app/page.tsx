"use client";

import { useState } from "react";
import { Header } from "@/components/Header";
import { LeadCardStack } from "@/components/LeadCardStack";
import { LeadDetailModal } from "@/components/LeadDetailModal";
import { Lead } from "@/components/LeadCard";

// Mock data for demonstration
const MOCK_LEADS: Lead[] = [
  {
    id: "1",
    reddit_id: "1abc123",
    title: "Looking for a Jira alternative that doesn't feel like a nightmare",
    content: "We're a small team of 8 and Jira is killing our productivity. Every simple task takes 10 clicks. Anyone found something better that's not too expensive?",
    subreddit: "startups",
    opportunity_score: 8.5,
    author: "frustrated_dev",
    created_at: new Date(Date.now() - 1000 * 60 * 30).toISOString(), // 30 min ago
    draft_reply: {
      casual: "Hey! Totally get the Jira fatigue. Have you looked at Linear? It's way more streamlined.",
      helpful: "I hear you on Jira being overwhelming. For a small team, I'd recommend checking out Linear or Notion's project management features.",
      empathetic: "Oh man, I've been there with Jira. It's like using a sledgehammer for every task. What helped our team was switching to something simpler.",
    },
    status: "new",
  },
  {
    id: "2",
    reddit_id: "2def456",
    title: "What tools do you use for customer feedback management?",
    content: "We're getting feedback from multiple channels - email, social, support tickets. Need something to centralize it all and find patterns. Budget is flexible for the right tool.",
    subreddit: "SaaS",
    opportunity_score: 9.2,
    author: "product_manager_jane",
    created_at: new Date(Date.now() - 1000 * 60 * 45).toISOString(), // 45 min ago
    draft_reply: {
      casual: "ProductBoard and Canny are popular choices! What's your team size?",
      helpful: "For centralizing feedback, here's what I've seen work well:\n\n1. Canny for public roadmaps\n2. ProductBoard for internal prioritization\n3. Typeform + Notion for simpler setups",
      empathetic: "Feedback chaos is real! We struggled with the same thing. The key is finding something your team will actually use.",
    },
    status: "new",
  },
  {
    id: "3",
    reddit_id: "3ghi789",
    title: "Anyone using AI for cold email personalization?",
    content: "Spending way too much time researching prospects and writing personalized first lines. There's gotta be a better way. What AI tools are you all using?",
    subreddit: "sales",
    opportunity_score: 7.8,
    author: "sales_hustler",
    created_at: new Date(Date.now() - 1000 * 60 * 120).toISOString(), // 2 hours ago
    status: "new",
  },
  {
    id: "4",
    reddit_id: "4jkl012",
    title: "Burned out on managing social media manually",
    content: "I'm a solo founder and spending 2+ hours a day just posting and engaging on social. It's not sustainable. What automation tools do you recommend that don't get your accounts banned?",
    subreddit: "Entrepreneur",
    opportunity_score: 6.5,
    author: "solo_grind",
    created_at: new Date(Date.now() - 1000 * 60 * 180).toISOString(), // 3 hours ago
    status: "new",
  },
  {
    id: "5",
    reddit_id: "5mno345",
    title: "Best practices for B2B SaaS onboarding?",
    content: "Our trial-to-paid conversion is terrible (like 2%). Pretty sure our onboarding experience is the culprit. Looking for frameworks, tools, or just general advice from people who've improved this.",
    subreddit: "SaaS",
    opportunity_score: 8.0,
    author: "growth_focused",
    created_at: new Date(Date.now() - 1000 * 60 * 60).toISOString(), // 1 hour ago
    draft_reply: {
      casual: "2% is rough but fixable! What does your current onboarding flow look like?",
      helpful: "Onboarding is everything for trial conversion. Here are some quick wins:\n\n1. Reduce time-to-value (get them to an 'aha' moment fast)\n2. Use interactive product tours\n3. Send triggered emails based on behavior, not time",
      empathetic: "I feel you - we were at 3% and it was demoralizing. The good news is that onboarding improvements usually have the highest ROI of any growth lever.",
    },
    status: "new",
  },
];

export default function DashboardPage() {
  const [leads, setLeads] = useState<Lead[]>(MOCK_LEADS);
  const [selectedLead, setSelectedLead] = useState<Lead | null>(null);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  const handleDismiss = (id: string) => {
    setLeads((prev) =>
      prev.map((lead) =>
        lead.id === id ? { ...lead, status: "dismissed" as const } : lead
      )
    );
  };

  const handleView = (lead: Lead) => {
    setSelectedLead(lead);
    setIsModalOpen(true);
  };

  const handleAction = (id: string) => {
    setLeads((prev) =>
      prev.map((lead) =>
        lead.id === id ? { ...lead, status: "actioned" as const } : lead
      )
    );
  };

  const handleRefresh = async () => {
    setIsLoading(true);
    // Simulate API call
    await new Promise((resolve) => setTimeout(resolve, 1500));
    setLeads(MOCK_LEADS);
    setIsLoading(false);
  };

  const newLeads = leads.filter((lead) => lead.status === "new");

  return (
    <div className="min-h-screen bg-background">
      <Header leadsToday={newLeads.length} />

      <main className="container py-8 px-4 md:px-6">
        <LeadCardStack
          leads={newLeads}
          onDismiss={handleDismiss}
          onView={handleView}
          onRefresh={handleRefresh}
          isLoading={isLoading}
        />
      </main>

      <LeadDetailModal
        lead={selectedLead}
        open={isModalOpen}
        onOpenChange={setIsModalOpen}
        onDismiss={handleDismiss}
        onAction={handleAction}
      />
    </div>
  );
}
