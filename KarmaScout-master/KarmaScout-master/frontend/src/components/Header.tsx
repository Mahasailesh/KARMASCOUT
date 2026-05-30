"use client";

import { useTheme } from "next-themes";
import { Button } from "@/components/ui/button";
import {
    DropdownMenu,
    DropdownMenuContent,
    DropdownMenuItem,
    DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Badge } from "@/components/ui/badge";
import { Sun, Moon, Settings, Zap, Menu } from "lucide-react";
import { Sheet, SheetContent, SheetTrigger } from "@/components/ui/sheet";
import Link from "next/link";

interface HeaderProps {
    leadsToday?: number;
}

export function Header({ leadsToday = 0 }: HeaderProps) {
    const { setTheme, theme } = useTheme();

    return (
        <header className="sticky top-0 z-50 w-full glass border-b">
            <div className="container flex h-16 items-center justify-between px-4 md:px-6">
                {/* Logo */}
                <Link href="/" className="flex items-center gap-2 group">
                    <div className="relative">
                        <div className="w-9 h-9 rounded-xl gradient-primary flex items-center justify-center shadow-lg shadow-primary/20 group-hover:shadow-primary/40 transition-shadow">
                            <Zap className="w-5 h-5 text-white" />
                        </div>
                        <div className="absolute -top-1 -right-1 w-3 h-3 bg-score-high rounded-full animate-pulse" />
                    </div>
                    <div className="hidden sm:block">
                        <h1 className="text-xl font-bold tracking-tight">
                            Karma<span className="gradient-text">Scout</span>
                        </h1>
                        <p className="text-[10px] text-muted-foreground -mt-1">Reddit Intelligence</p>
                    </div>
                </Link>

                {/* Desktop Nav */}
                <nav className="hidden md:flex items-center gap-6">
                    <Link
                        href="/"
                        className="text-sm font-medium text-muted-foreground hover:text-foreground transition-colors"
                    >
                        Dashboard
                    </Link>
                    <Link
                        href="/onboarding"
                        className="text-sm font-medium text-muted-foreground hover:text-foreground transition-colors"
                    >
                        Settings
                    </Link>
                </nav>

                {/* Right Section */}
                <div className="flex items-center gap-3">
                    {/* Leads Today Badge */}
                    {leadsToday > 0 && (
                        <Badge variant="secondary" className="hidden sm:flex gap-1.5 px-3 py-1">
                            <span className="w-2 h-2 rounded-full bg-score-high animate-pulse" />
                            <span className="font-semibold">{leadsToday}</span>
                            <span className="text-muted-foreground">leads today</span>
                        </Badge>
                    )}

                    {/* Theme Toggle */}
                    <DropdownMenu>
                        <DropdownMenuTrigger asChild>
                            <Button variant="ghost" size="icon" className="rounded-xl">
                                <Sun className="h-4 w-4 rotate-0 scale-100 transition-all dark:-rotate-90 dark:scale-0" />
                                <Moon className="absolute h-4 w-4 rotate-90 scale-0 transition-all dark:rotate-0 dark:scale-100" />
                                <span className="sr-only">Toggle theme</span>
                            </Button>
                        </DropdownMenuTrigger>
                        <DropdownMenuContent align="end" className="glass-strong">
                            <DropdownMenuItem onClick={() => setTheme("light")}>
                                <Sun className="mr-2 h-4 w-4" />
                                Light
                            </DropdownMenuItem>
                            <DropdownMenuItem onClick={() => setTheme("dark")}>
                                <Moon className="mr-2 h-4 w-4" />
                                Dark
                            </DropdownMenuItem>
                            <DropdownMenuItem onClick={() => setTheme("system")}>
                                <Settings className="mr-2 h-4 w-4" />
                                System
                            </DropdownMenuItem>
                        </DropdownMenuContent>
                    </DropdownMenu>

                    {/* Mobile Menu */}
                    <Sheet>
                        <SheetTrigger asChild>
                            <Button variant="ghost" size="icon" className="md:hidden rounded-xl">
                                <Menu className="h-5 w-5" />
                            </Button>
                        </SheetTrigger>
                        <SheetContent side="right" className="glass-strong w-72">
                            <nav className="flex flex-col gap-4 mt-8">
                                <Link
                                    href="/"
                                    className="text-lg font-medium hover:text-primary transition-colors"
                                >
                                    Dashboard
                                </Link>
                                <Link
                                    href="/onboarding"
                                    className="text-lg font-medium hover:text-primary transition-colors"
                                >
                                    Settings
                                </Link>
                            </nav>
                        </SheetContent>
                    </Sheet>
                </div>
            </div>
        </header>
    );
}
