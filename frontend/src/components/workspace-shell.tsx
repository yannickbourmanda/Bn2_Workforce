"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { Suspense } from "react";
import { useTranslations } from "next-intl";
import {
  Activity,
  AlignLeft,
  ArrowUpRight,
  Bell,
  BriefcaseBusiness,
  Building2,
  CalendarDays,
  CheckSquare,
  ChevronDown,
  FileText,
  LayoutDashboard,
  LogOut,
  Menu,
  Package,
  Settings,
  Shield,
  UserRound,
  Users,
  X,
} from "lucide-react";
import { useEffect, useState } from "react";
import { BrandMark } from "@/components/brand-mark";
import { ProfileAvatar } from "@/components/profile-avatar";
import { LanguageSelector } from "@/components/locale-provider";
import { useAuth } from "@/components/auth-provider";
import { useApiList } from "@/lib/use-api-list";
import type { NotificationRecord } from "@/lib/types";
import { ErrorState, LoadingState } from "@/components/workforce/ui";

const navigation = [
  { label: "navDashboard", href: "/dashboard", icon: LayoutDashboard, permission: "dashboard.view" },
  { label: "navEmployees", href: "/employees", icon: Users, permission: "employees.view" },
  { label: "navOrganisation", href: "/organisation", icon: Building2, permission: "organisation.view" },
  { label: "navRecruitment", href: "/recruitment", icon: BriefcaseBusiness, permission: "recruitment.view" },
  { label: "navOnboarding", href: "/onboarding", icon: AlignLeft, permission: "onboarding.view" },
  { label: "navOffboarding", href: "/offboarding", icon: ArrowUpRight, permission: "offboarding.view" },
  { label: "navAttendance", href: "/attendance", icon: CalendarDays, permission: "attendance.view" },
  { label: "navLeave", href: "/leave", icon: CheckSquare, permission: "leave.view" },
  { label: "navTasks", href: "/tasks", icon: CheckSquare, permission: "tasks.view" },
  { label: "navDocuments", href: "/documents", icon: FileText, permission: "documents.view" },
  { label: "navAssets", href: "/assets", icon: Package, permission: "assets.view" },
  { label: "navAnalytics", href: "/analytics", icon: Activity, permission: "analytics.view" },
  { label: "navApprovals", href: "/approvals", icon: Shield, permission: "approvals.decide" },
  { label: "navAudit", href: "/audit", icon: Shield, permission: "audit.view" },
  { label: "navNotifications", href: "/notifications", icon: Bell, permission: "dashboard.view" },
] as const;

function ShellContent({ children }: { children: React.ReactNode }) {
  const { user, logout, state, refresh, error } = useAuth();
  const t = useTranslations();
  const router = useRouter();
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const [logoutError, setLogoutError] = useState("");
  const notifications = useApiList<NotificationRecord>("/notifications/?page=1");

  useEffect(() => {
    if (state === "unauthenticated") router.replace("/login");
  }, [router, state]);

  if (state === "checking") {
    return <LoadingState label="Checking your session..." />;
  }
  if (state === "error") {
    return (
      <main className="mx-auto max-w-xl p-8">
        <div className="mb-6 flex items-center gap-3">
          <BrandMark size={56} />
          <span className="font-semibold text-bn2-navy">{t("product")}</span>
        </div>
        <ErrorState message={error ?? "The Workforce API is unavailable. Check that the backend is running and try again."} onRetry={() => void refresh()} />
        <Link href="/login" className="mt-4 inline-block text-sm font-semibold text-bn2-blue underline">{t("signIn")}</Link>
      </main>
    );
  }
  if (!user) {
    return <LoadingState label="Redirecting to sign in..." />;
  }

  const allowedNavigation = navigation.filter((item) =>
    item.href === "/approvals" || user.permissions.includes(item.permission),
  );
  const unreadCount = notifications.data?.results.filter((item) => !item.is_read).length ?? 0;
  const currentLabel = t(navigation.find((item) => item.href === pathname)?.label ?? "navProfile");

  async function signOut() {
    setLogoutError("");
    try {
      await logout();
      router.replace("/login");
    } catch (reason) {
      setLogoutError(reason instanceof Error ? reason.message : "Sign out failed.");
    }
  }

  return (
    <div className="min-h-screen bg-bn2-background">
      {mobileOpen && (
        <button
          type="button"
          aria-label={t("closeNavigation")}
          className="fixed inset-0 z-40 bg-slate-950/40 lg:hidden"
          onClick={() => setMobileOpen(false)}
        />
      )}
      <aside
        className={`workspace-sidebar fixed inset-y-0 left-0 z-50 flex w-[272px] flex-col border-r border-bn2-border bg-white transition-transform duration-200 lg:visible lg:translate-x-0 ${mobileOpen ? "visible translate-x-0" : "invisible -translate-x-full"}`}
        aria-label={t("primaryNavigation")}
      >
        <div className="flex h-[76px] items-center justify-between border-b border-bn2-border px-5">
          <Link href="/dashboard" className="flex items-center gap-3" onClick={() => setMobileOpen(false)}>
            <BrandMark size={42} priority />
            <span>
              <span className="block text-sm font-bold text-bn2-navy">Workforce</span>
            </span>
          </Link>
          <button type="button" className="rounded-md p-2 text-slate-600 focus-visible:outline-2 lg:hidden" aria-label={t("closeNavigation")} onClick={() => setMobileOpen(false)}>
            <X size={19} />
          </button>
        </div>
        <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4" aria-label={t("primaryNavigation")}>
          {allowedNavigation.map((item) => {
            const Icon = item.icon;
            const active = pathname === item.href || (item.href !== "/dashboard" && pathname.startsWith(`${item.href}/`));
            return (
              <Link
                key={item.href}
                href={item.href}
                aria-current={active ? "page" : undefined}
                onClick={() => setMobileOpen(false)}
                className={`flex min-h-11 items-center gap-3 rounded-lg px-3 text-sm font-medium transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-bn2-blue ${active ? "bg-bn2-navy text-white" : "text-slate-600 hover:bg-slate-100 hover:text-bn2-navy"}`}
              >
                <Icon size={18} className={active ? "text-bn2-yellow" : "text-slate-400"} aria-hidden="true" />
                {t(item.label)}
              </Link>
            );
          })}
          <Link
            href="/profile"
            aria-current={pathname === "/profile" ? "page" : undefined}
            onClick={() => setMobileOpen(false)}
            className={`flex min-h-11 items-center gap-3 rounded-lg px-3 text-sm font-medium focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-bn2-blue ${pathname === "/profile" ? "bg-bn2-navy text-white" : "text-slate-600 hover:bg-slate-100"}`}
          >
            <UserRound size={18} aria-hidden="true" /> {t("navProfile")}
          </Link>
          <Link
            href="/settings"
            onClick={() => setMobileOpen(false)}
            className={`flex min-h-11 items-center gap-3 rounded-lg px-3 text-sm font-medium focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-bn2-blue ${pathname === "/settings" ? "bg-bn2-navy text-white" : "text-slate-600 hover:bg-slate-100"}`}
          >
            <Settings size={18} aria-hidden="true" /> {t("navSettings")}
          </Link>
        </nav>
        <div className="border-t border-bn2-border p-3">
          {logoutError && <p className="mb-2 px-2 text-xs text-red-700" role="alert">{logoutError}</p>}
          <button type="button" onClick={() => void signOut()} className="flex min-h-10 w-full items-center gap-3 rounded-lg px-3 text-sm font-medium text-slate-600 hover:bg-slate-100 focus-visible:outline-2">
            <LogOut size={18} aria-hidden="true" /> {t("signOut")}
          </button>
        </div>
      </aside>

      <div className="workspace-content min-h-screen lg:pl-[272px]">
        <header className="sticky top-0 z-30 flex min-h-[68px] items-center justify-between border-b border-bn2-border bg-white px-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-3">
            <button type="button" aria-label={t("openNavigation")} aria-expanded={mobileOpen} className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 focus-visible:outline-2 lg:hidden" onClick={() => setMobileOpen(true)}>
              <Menu size={20} />
            </button>
            <Link href="/dashboard" className="lg:hidden" aria-label="BN2 Workforce home">
              <BrandMark size={30} />
            </Link>
            <p className="text-sm text-slate-500">
              <span className="hidden sm:inline">Workspace&nbsp; / &nbsp;</span>
              <span className="font-semibold text-bn2-navy">{currentLabel}</span>
            </p>
          </div>
          <div className="flex items-center gap-2 sm:gap-4">
            <LanguageSelector className="hidden sm:block" />
            <Link href="/notifications" className="relative rounded-lg p-2 text-slate-600 hover:bg-slate-100 focus-visible:outline-2" aria-label={`${t("navNotifications")}${unreadCount ? `, ${unreadCount} unread` : ""}`}>
              <Bell size={19} aria-hidden="true" />
              {unreadCount > 0 && <span className="absolute right-1 top-1 h-2 w-2 rounded-full bg-red-500" />}
            </Link>
            <div className="relative">
              <button
                type="button"
                aria-label={`Open profile menu for ${user.first_name} ${user.last_name}`}
                aria-haspopup="menu"
                aria-expanded={profileOpen}
                onClick={() => setProfileOpen((open) => !open)}
                className="flex min-h-10 items-center gap-2 rounded-lg px-2 hover:bg-slate-100 focus-visible:outline-2"
              >
                <ProfileAvatar imageUrl={user.profile_image_url} name={`${user.first_name} ${user.last_name}`} size={32} />
                <span className="hidden max-w-[180px] text-left sm:block">
                  <span className="block truncate text-xs font-semibold">{user.first_name} {user.last_name}</span>
                  <span className="block truncate text-[11px] text-bn2-muted">{user.role?.name ?? "Workforce user"}</span>
                </span>
                <ChevronDown size={15} aria-hidden="true" />
              </button>
              {profileOpen && (
                <div role="menu" className="profile-menu absolute right-0 top-full z-40 mt-2 w-56 rounded-lg border border-bn2-border bg-white p-2 shadow-lg">
                  <Link role="menuitem" className="block rounded-md px-3 py-2 text-sm hover:bg-slate-50" href="/profile" onClick={() => setProfileOpen(false)}>{t("navProfile")}</Link>
                  <Link role="menuitem" className="block rounded-md px-3 py-2 text-sm hover:bg-slate-50" href="/settings" onClick={() => setProfileOpen(false)}>{t("navSettings")}</Link>
                  <button role="menuitem" type="button" className="w-full rounded-md px-3 py-2 text-left text-sm text-red-700 hover:bg-red-50" onClick={() => void signOut()}>{t("signOut")}</button>
                </div>
              )}
            </div>
          </div>
        </header>
        <main id="main-content" className="mx-auto w-full max-w-[1600px] p-4 sm:p-6 lg:p-8">
          {children}
        </main>
      </div>
    </div>
  );
}

export function WorkspaceShell({ children }: { children: React.ReactNode }) {
  return (
    <Suspense fallback={<LoadingState label="Loading workspace..." />}>
      <ShellContent>{children}</ShellContent>
    </Suspense>
  );
}
