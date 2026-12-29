import React, { type ReactElement, type ReactNode } from 'react';
import Link from '@docusaurus/Link';
import Heading from '@theme/Heading';
import styles from './styles.module.css';

type FeatureItem = {
  title: string;
  to: string;
  icon: ReactNode;
  description: ReactNode;
};

const iconProps = {
  width: 28,
  height: 28,
  viewBox: '0 0 24 24',
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 1.8,
  strokeLinecap: 'round' as const,
  strokeLinejoin: 'round' as const,
  'aria-hidden': true,
};

const featureList: FeatureItem[] = [
  {
    title: 'Data',
    to: '/docs/data',
    icon: (
      <svg {...iconProps}>
        <ellipse cx="12" cy="5" rx="8" ry="3" />
        <path d="M4 5v6c0 1.66 3.58 3 8 3s8-1.34 8-3V5" />
        <path d="M4 11v6c0 1.66 3.58 3 8 3s8-1.34 8-3v-6" />
      </svg>
    ),
    description: (
      <>
        The data engineering lifecycle, from architecture and ingestion to modeling,
        plus HDFS, data lakes, Parquet, Spark, Kafka, Iceberg and governance.
      </>
    ),
  },
  {
    title: 'Programming',
    to: '/docs/programming',
    icon: (
      <svg {...iconProps}>
        <polyline points="8 6 2 12 8 18" />
        <polyline points="16 6 22 12 16 18" />
        <line x1="14" y1="4" x2="10" y2="20" />
      </svg>
    ),
    description: (
      <>
        Writing pipeline code that lasts: SOLID, DRY, KISS and YAGNI, clean code,
        design patterns, clean architecture, functional programming and concurrency.
      </>
    ),
  },
  {
    title: 'Cloud',
    to: '/docs/cloud',
    icon: (
      <svg {...iconProps}>
        <path d="M17.5 19H7a5 5 0 1 1 1.1-9.88A6 6 0 0 1 19.5 11 4 4 0 0 1 17.5 19z" />
      </svg>
    ),
    description: (
      <>
        Cloud concepts and the twelve-factor app, then the services of AWS, Azure
        and Google Cloud for compute, storage, networking and streaming.
      </>
    ),
  },
  {
    title: 'DevOps',
    to: '/docs/devops',
    icon: (
      <svg {...iconProps}>
        <path d="M12 2.5l8 4.5v10l-8 4.5L4 17V7l8-4.5z" />
        <path d="M4 7l8 4.5L20 7" />
        <path d="M12 11.5v10" />
      </svg>
    ),
    description: (
      <>
        Infrastructure as code with Terraform, running workloads on Kubernetes,
        and managing secrets with HashiCorp Vault.
      </>
    ),
  },
  {
    title: 'Security',
    to: '/docs/security',
    icon: (
      <svg {...iconProps}>
        <path d="M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6l8-3z" />
        <rect x="9" y="11" width="6" height="5" rx="1" />
        <path d="M10 11V9.5a2 2 0 0 1 4 0V11" />
      </svg>
    ),
    description: (
      <>
        Protecting data end to end: identity and access, encryption, secrets
        management, platform hardening, privacy and governance.
      </>
    ),
  },
  {
    title: 'Agentic AI',
    to: '/docs/agentic-ai',
    icon: (
      <svg {...iconProps}>
        <rect x="5" y="8" width="14" height="11" rx="3" />
        <path d="M12 4v4" />
        <circle cx="12" cy="3.5" r="1" />
        <circle cx="9.5" cy="13" r="1" />
        <circle cx="14.5" cy="13" r="1" />
        <path d="M2 13v2M22 13v2" />
      </svg>
    ),
    description: (
      <>
        The AI concepts a data engineer needs, and how to build the data platforms
        that models and AI agents depend on.
      </>
    ),
  },
];

function Feature({ title, to, icon, description }: FeatureItem): ReactElement {
  return (
    <div className={styles.featureCol}>
      <Link to={to} className={styles.featureCard}>
        <div className={styles.featureIcon}>{icon}</div>
        <Heading as="h3" className={styles.featureTitle}>
          {title}
        </Heading>
        <p className={styles.featureText}>{description}</p>
        <span className={styles.featureMore}>Explore {title} →</span>
      </Link>
    </div>
  );
}

export default function HomepageFeatures(): ReactElement {
  return (
    <section className={styles.features}>
      <div className="container">
        <Heading as="h2" className={styles.sectionTitle}>
          What you'll find in the docs
        </Heading>
        <div className={styles.grid}>
          {featureList.map((item) => (
            <Feature key={item.title} {...item} />
          ))}
        </div>
      </div>
    </section>
  );
}
