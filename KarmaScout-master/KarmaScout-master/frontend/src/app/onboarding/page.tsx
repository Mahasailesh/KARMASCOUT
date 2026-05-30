"use client";

import { useRouter } from "next/navigation";
import { OnboardingWizard } from "@/components/OnboardingWizard";

export default function OnboardingPage() {
    const router = useRouter();

    const handleComplete = async (data: {
        productName: string;
        productDescription: string;
        keywords: string[];
        competitors: string[];
        subreddits: string[];
    }) => {
        console.log("Onboarding complete, saving to backend:", data);

        // 1. Save Monitors to Backend
        try {
            await Promise.all(
                data.subreddits.map(subreddit =>
                    fetch("http://localhost:8000/api/monitors/", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({ subreddit })
                    })
                )
            );
            console.log("Subreddits registered successfully.");
        } catch (error) {
            console.error("Failed to register subreddits:", error);
        }

        // 2. Store in localStorage for local state
        localStorage.setItem("karmascout_settings", JSON.stringify(data));
        router.push("/");
    };

    return <OnboardingWizard onComplete={handleComplete} />;
}
