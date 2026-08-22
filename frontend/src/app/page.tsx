import { SiteLayout } from "@/components/layout/site-layout";
import {
  HeroSection,
  FeaturesSection,
  CtaSection,
} from "@/components/landing/hero";

export default function HomePage() {
  return (
    <SiteLayout>
      <HeroSection />
      <FeaturesSection />
      <CtaSection />
    </SiteLayout>
  );
}
