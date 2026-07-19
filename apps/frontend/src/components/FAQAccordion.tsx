import { useState } from 'react';

type Item = {
  question: string;
  answer: string;
};

const items: Item[] = [
  { question: 'How quickly can we get started?', answer: 'Most teams launch their first audit in under 30 minutes.' },
  { question: 'Is the platform suitable for regulated operations?', answer: 'Yes, AuditIQ is designed with enterprise-grade controls and auditability in mind.' },
];

export function FAQAccordion() {
  const [openIndex, setOpenIndex] = useState<number | null>(0);

  return (
    <section className="mx-auto max-w-4xl px-6 py-16">
      <h2 className="mb-8 text-2xl font-semibold text-slate-50">Frequently asked questions</h2>
      <div className="space-y-3">
        {items.map((item, index) => (
          <div key={item.question} className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
            <button className="flex w-full items-center justify-between text-left text-slate-50" onClick={() => setOpenIndex(openIndex === index ? null : index)}>
              <span>{item.question}</span>
              <span>{openIndex === index ? '−' : '+'}</span>
            </button>
            {openIndex === index ? <p className="mt-3 text-sm text-slate-400">{item.answer}</p> : null}
          </div>
        ))}
      </div>
    </section>
  );
}
