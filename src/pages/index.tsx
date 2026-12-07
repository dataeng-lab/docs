import type {ReactNode} from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import useBaseUrl from '@docusaurus/useBaseUrl';
import Layout from '@theme/Layout';
import HomepageFeatures from '@site/src/components/HomepageFeatures';
import Heading from '@theme/Heading';

import styles from './index.module.css';

const PLATFORM_URL = 'https://dataenglab.com/';

function HomepageHeader() {
  const {siteConfig} = useDocusaurusContext();
  return (
    <header className={clsx('hero hero--primary', styles.heroBanner)}>
      <div className="container">
        <img
          src={useBaseUrl('/img/dataenglab-icon.png')}
          alt=""
          width={72}
          height={72}
          className={styles.heroLogo}
        />
        <p className={styles.eyebrow}>{siteConfig.tagline}</p>
        <Heading as="h1" className="hero__title">
          {siteConfig.title}
        </Heading>
        <p className="hero__subtitle">
          The documentation behind{' '}
          <Link to={PLATFORM_URL} className={styles.heroLink}>
            dataenglab.com
          </Link>
          . Understand the concepts here, then put them into practice on the platform.
        </p>
        <div className={styles.buttons}>
          <Link className="button button--secondary button--lg" to={PLATFORM_URL}>
            Start Practicing ⏱️
          </Link>
          <Link className={clsx('button button--lg', styles.buttonGhost)} to="/docs/Home">
            Read the docs
          </Link>
        </div>
      </div>
    </header>
  );
}

const steps = [
  {
    number: '1',
    title: 'Learn the concept',
    text: 'Each page explains one topic in plain language: what it is, why it exists, and the trade-offs that come with it.',
  },
  {
    number: '2',
    title: 'Practice on DataEngLab',
    text: 'Apply what you read on dataenglab.com, with hands-on exercises built around the same topics.',
  },
  {
    number: '3',
    title: 'Come back when you need it',
    text: 'Use the docs as a reference while you practice and later on the job: configs, commands and best practices in one place.',
  },
];

function HowItWorks() {
  return (
    <section className={styles.howItWorks}>
      <div className="container">
        <Heading as="h2" className={styles.sectionTitle}>
          Learn here, practice there
        </Heading>
        <p className={styles.sectionLead}>
          These docs and the DataEngLab platform are designed to be used together.
        </p>
        <div className={styles.steps}>
          {steps.map((step) => (
            <div key={step.number} className={styles.step}>
              <span className={styles.stepNumber}>{step.number}</span>
              <Heading as="h3" className={styles.stepTitle}>
                {step.title}
              </Heading>
              <p className={styles.stepText}>{step.text}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

function CallToAction() {
  return (
    <section className={styles.cta}>
      <div className="container">
        <Heading as="h2" className={styles.ctaTitle}>
          Ready to get your hands dirty?
        </Heading>
        <p className={styles.ctaText}>
          Reading is the first step. Building is how it sticks.
        </p>
        <div className={styles.buttons}>
          <Link className="button button--primary button--lg" to={PLATFORM_URL}>
            Go to dataenglab.com
          </Link>
        </div>
      </div>
    </section>
  );
}

export default function Home(): ReactNode {
  const {siteConfig} = useDocusaurusContext();
  return (
    <Layout
      title={siteConfig.tagline}
      description="The documentation of the DataEngLab platform: data engineering concepts, Spark, Kafka, Iceberg, programming, cloud, security and agentic AI, explained clearly.">
      <HomepageHeader />
      <main>
        <HomepageFeatures />
        <HowItWorks />
        <CallToAction />
      </main>
    </Layout>
  );
}
