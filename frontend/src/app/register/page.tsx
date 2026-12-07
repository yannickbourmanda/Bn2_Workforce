import { Suspense } from "react";
import { InvitationRegistrationForm } from "@/components/invitation-registration-form";

export default function RegisterPage({
  searchParams,
}: {
  searchParams: Promise<{ uid?: string; token?: string }>;
}) {
  return (
    <Suspense fallback={<main className="grid min-h-screen place-items-center bg-bn2-background text-sm text-bn2-muted" role="status">Loading invitation…</main>}>
      <RegistrationPageContent searchParams={searchParams} />
    </Suspense>
  );
}

async function RegistrationPageContent({
  searchParams,
}: {
  searchParams: Promise<{ uid?: string; token?: string }>;
}) {
  const { uid, token } = await searchParams;
  return <InvitationRegistrationForm uid={uid ?? null} token={token ?? null} />;
}
