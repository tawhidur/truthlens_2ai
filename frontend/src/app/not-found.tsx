import Link from "next/link";
import { Home, Search } from "lucide-react";
import { SiteLayout } from "@/components/layout/site-layout";
import { Button } from "@/components/ui/button";

export default function NotFound() {
  return (
    <SiteLayout>
      <section className="relative flex min-h-[70vh] items-center justify-center overflow-hidden px-4">
        <div className="aurora" aria-hidden="true" />
        <div className="relative z-10 text-center">
          <p className="text-7xl font-extrabold tracking-tight text-gradient">404</p>
          <h1 className="mt-4 text-2xl font-bold">Page not found</h1>
          <p className="mx-auto mt-2 max-w-md text-muted">
            The page you&rsquo;re looking for doesn&rsquo;t exist or may have moved.
          </p>
          <div className="mt-8 flex flex-col items-center justify-center gap-3 sm:flex-row">
            <Button asChild>
              <Link href="/">
                <Home className="h-4 w-4" /> Back home
              </Link>
            </Button>
            <Button asChild variant="secondary">
              <Link href="/analyze">
                <Search className="h-4 w-4" /> Analyze media
              </Link>
            </Button>
          </div>
        </div>
      </section>
    </SiteLayout>
  );
}
