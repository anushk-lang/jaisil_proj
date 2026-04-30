import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { X, MapPin, ArrowRight, ChevronLeft, ChevronRight, Send, CheckCircle2, Loader2 } from 'lucide-react';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Textarea } from '../ui/textarea';

export function ProjectShowcase({ projects, applicationSlug, featuredFamilies }) {
  const [selectedProject, setSelectedProject] = useState(null);
  const [showQuoteForm, setShowQuoteForm] = useState(false);
  const [quoteSubmitted, setQuoteSubmitted] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [formData, setFormData] = useState({ name: '', email: '', company: '', phone: '', message: '' });

  if (!projects || projects.length === 0) return null;

  const familyLookup = {};
  if (featuredFamilies) {
    featuredFamilies.forEach(f => { familyLookup[f.family] = f; });
  }

  const navigateProject = (direction) => {
    if (!selectedProject) return;
    const idx = projects.findIndex(p => p.id === selectedProject.id);
    const next = direction === 'next'
      ? projects[(idx + 1) % projects.length]
      : projects[(idx - 1 + projects.length) % projects.length];
    setSelectedProject(next);
    setShowQuoteForm(false);
    setQuoteSubmitted(false);
  };

  const closeModal = () => {
    setSelectedProject(null);
    setShowQuoteForm(false);
    setQuoteSubmitted(false);
    setFormData({ name: '', email: '', company: '', phone: '', message: '' });
  };

  const handleSubmitQuote = async (e) => {
    e.preventDefault();
    if (!formData.name || !formData.email) return;
    setSubmitting(true);
    try {
      const API = process.env.REACT_APP_BACKEND_URL || '';
      await fetch(`${API}/api/project-quote-requests`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          project_name: selectedProject.name,
          project_id: selectedProject.id,
          application: applicationSlug,
          tagged_families: selectedProject.taggedFamilies,
          lighting_categories: selectedProject.categories,
          ...formData,
        }),
      });
      setQuoteSubmitted(true);
      setFormData({ name: '', email: '', company: '', phone: '', message: '' });
    } catch (err) {
      console.error('Quote submission failed:', err);
    } finally {
      setSubmitting(false);
    }
  };

  const openQuote = () => {
    setShowQuoteForm(true);
    setQuoteSubmitted(false);
  };

  return (
    <div data-testid="project-showcase">
      {/* Project Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {projects.map((project) => (
          <button
            key={project.id}
            onClick={() => { setSelectedProject(project); setShowQuoteForm(false); setQuoteSubmitted(false); }}
            className="group text-left rounded-lg overflow-hidden border border-[hsl(var(--border))] bg-[hsl(var(--card))] hover:border-[hsl(var(--primary))]/40 hover:shadow-xl transition-all duration-300"
            data-testid={`project-card-${project.id}`}
          >
            <div className="relative aspect-[16/10] overflow-hidden">
              <img
                src={project.image}
                alt={project.name}
                className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-700"
                loading="lazy"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-black/70 via-transparent to-transparent" />
              <div className="absolute bottom-0 left-0 right-0 p-4">
                <h3 className="text-white font-semibold text-lg leading-tight"
                    style={{ fontFamily: 'Satoshi, system-ui' }}>
                  {project.name}
                </h3>
                <div className="flex items-center gap-1.5 text-white/70 text-xs mt-1">
                  <MapPin className="h-3 w-3" />
                  {project.location}
                </div>
              </div>
            </div>
            <div className="p-4">
              <p className="text-xs text-[hsl(var(--muted-foreground))] line-clamp-2 mb-3"
                 style={{ fontFamily: 'Inter, system-ui' }}>
                {project.description}
              </p>
              <div className="flex flex-wrap gap-1.5">
                {project.taggedFamilies.map(fam => (
                  <span key={fam}
                    className="text-[10px] font-medium px-2 py-0.5 rounded-full bg-[hsl(var(--primary))]/10 text-[hsl(var(--primary))]">
                    {fam}
                  </span>
                ))}
              </div>
            </div>
          </button>
        ))}
      </div>

      {/* Project Detail Modal */}
      {selectedProject && (
        <div
          className="fixed inset-0 z-[200] flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm"
          onClick={closeModal}
          data-testid="project-modal"
        >
          <div
            className="relative w-full max-w-5xl max-h-[90vh] bg-[hsl(var(--card))] rounded-xl overflow-hidden shadow-2xl flex flex-col"
            onClick={(e) => e.stopPropagation()}
          >
            {/* Modal Header */}
            <div className="relative flex-shrink-0">
              <img
                src={selectedProject.image}
                alt={selectedProject.name}
                className="w-full h-[280px] object-cover"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/20 to-transparent" />
              <div className="absolute bottom-0 left-0 right-0 p-6">
                <h3 className="text-white text-3xl font-bold mb-1"
                    style={{ fontFamily: 'Satoshi, system-ui' }}>
                  {selectedProject.name}
                </h3>
                <div className="flex items-center gap-2 text-white/70 text-sm">
                  <MapPin className="h-4 w-4" />
                  {selectedProject.location}
                </div>
              </div>
              <button
                onClick={closeModal}
                className="absolute top-4 right-4 p-2 rounded-full bg-black/50 text-white hover:bg-black/70 transition-colors"
                data-testid="project-modal-close"
              >
                <X className="h-5 w-5" />
              </button>
              <button
                onClick={() => navigateProject('prev')}
                className="absolute left-4 top-1/2 -translate-y-1/2 p-2 rounded-full bg-black/50 text-white hover:bg-black/70 transition-colors"
              >
                <ChevronLeft className="h-5 w-5" />
              </button>
              <button
                onClick={() => navigateProject('next')}
                className="absolute right-4 top-1/2 -translate-y-1/2 p-2 rounded-full bg-black/50 text-white hover:bg-black/70 transition-colors"
              >
                <ChevronRight className="h-5 w-5" />
              </button>
            </div>

            {/* Modal Body */}
            <div className="p-6 overflow-y-auto flex-1">
              <p className="text-sm text-[hsl(var(--muted-foreground))] mb-4 leading-relaxed"
                 style={{ fontFamily: 'Inter, system-ui' }}>
                {selectedProject.description}
              </p>

              {selectedProject.highlight && (
                <div className="bg-[hsl(var(--primary))]/5 border border-[hsl(var(--primary))]/20 rounded-lg p-3 mb-5">
                  <p className="text-xs font-medium text-[hsl(var(--primary))]">KEY HIGHLIGHT</p>
                  <p className="text-sm text-[hsl(var(--foreground))] mt-1">{selectedProject.highlight}</p>
                </div>
              )}

              {/* Lighting Categories Used */}
              <div className="mb-5">
                <h4 className="text-xs uppercase tracking-wider font-semibold text-[hsl(var(--muted-foreground))] mb-2">
                  Lighting Solutions Used
                </h4>
                <div className="flex flex-wrap gap-2">
                  {selectedProject.categories.map(cat => (
                    <span key={cat}
                      className="text-xs px-3 py-1 rounded-full border border-[hsl(var(--border))] text-[hsl(var(--foreground))]">
                      {cat}
                    </span>
                  ))}
                </div>
              </div>

              {/* Tagged Product Families */}
              <div className="mb-6">
                <h4 className="text-xs uppercase tracking-wider font-semibold text-[hsl(var(--muted-foreground))] mb-3">
                  Products Used in This Project
                </h4>
                <div className="grid grid-cols-3 gap-3">
                  {selectedProject.taggedFamilies.map(famName => {
                    const fam = familyLookup[famName];
                    if (!fam) {
                      return (
                        <div key={famName}
                          className="p-3 rounded-lg border border-[hsl(var(--border))] bg-[hsl(var(--muted))]">
                          <p className="text-xs font-bold uppercase">{famName}</p>
                        </div>
                      );
                    }
                    const BACKEND = process.env.REACT_APP_BACKEND_URL || '';
                    const imgSrc = fam.image ? (fam.image.startsWith('http') ? fam.image : `${BACKEND}${fam.image}`) : '';
                    return (
                      <Link
                        key={famName}
                        to={`/lumi-indoor/${fam.family_slug}`}
                        className="flex items-center gap-3 p-3 rounded-lg border border-[hsl(var(--border))] bg-[hsl(var(--muted))]/50 hover:border-[hsl(var(--primary))]/40 hover:shadow-md transition-all group"
                        data-testid={`project-product-${fam.family_slug}`}
                      >
                        {imgSrc && (
                          <img src={imgSrc} alt={famName}
                            className="w-12 h-12 object-contain rounded bg-white p-1" />
                        )}
                        <div className="flex-1 min-w-0">
                          <p className="text-xs font-bold uppercase truncate">{famName}</p>
                          <p className="text-[10px] text-[hsl(var(--muted-foreground))] truncate">{fam.reason}</p>
                        </div>
                        <ArrowRight className="h-3 w-3 text-[hsl(var(--muted-foreground))] group-hover:text-[hsl(var(--primary))] transition-colors flex-shrink-0" />
                      </Link>
                    );
                  })}
                </div>
              </div>

              {/* Request Quote CTA / Form */}
              {!showQuoteForm && !quoteSubmitted && (
                <div className="bg-gradient-to-r from-[hsl(var(--primary))]/5 to-[hsl(var(--primary))]/10 border border-[hsl(var(--primary))]/20 rounded-xl p-5 text-center">
                  <p className="text-sm font-semibold text-[hsl(var(--foreground))] mb-1"
                     style={{ fontFamily: 'Satoshi, system-ui' }}>
                    Inspired by this project?
                  </p>
                  <p className="text-xs text-[hsl(var(--muted-foreground))] mb-4">
                    Request a similar lighting design for your {selectedProject.categories[0]?.toLowerCase() || 'retail'} space. We'll include recommendations for {selectedProject.taggedFamilies.join(', ')}.
                  </p>
                  <Button
                    onClick={openQuote}
                    className="bg-[hsl(var(--primary))] text-[hsl(var(--primary-foreground))]"
                    data-testid="request-quote-btn"
                  >
                    <Send className="mr-2 h-4 w-4" />
                    Request Project Lighting Quote
                  </Button>
                </div>
              )}

              {/* Quote Form */}
              {showQuoteForm && !quoteSubmitted && (
                <div className="border border-[hsl(var(--primary))]/20 rounded-xl p-5 bg-[hsl(var(--muted))]/30" data-testid="quote-form">
                  <h4 className="text-sm font-semibold mb-1" style={{ fontFamily: 'Satoshi, system-ui' }}>
                    Request a Quote — {selectedProject.name} Style
                  </h4>
                  <p className="text-xs text-[hsl(var(--muted-foreground))] mb-4">
                    Pre-selected products: {selectedProject.taggedFamilies.join(', ')}
                  </p>
                  <form onSubmit={handleSubmitQuote} className="space-y-3">
                    <div className="grid grid-cols-2 gap-3">
                      <Input
                        placeholder="Your name *"
                        value={formData.name}
                        onChange={(e) => setFormData(p => ({ ...p, name: e.target.value }))}
                        required
                        data-testid="quote-name"
                      />
                      <Input
                        type="email"
                        placeholder="Email address *"
                        value={formData.email}
                        onChange={(e) => setFormData(p => ({ ...p, email: e.target.value }))}
                        required
                        data-testid="quote-email"
                      />
                    </div>
                    <div className="grid grid-cols-2 gap-3">
                      <Input
                        placeholder="Company"
                        value={formData.company}
                        onChange={(e) => setFormData(p => ({ ...p, company: e.target.value }))}
                        data-testid="quote-company"
                      />
                      <Input
                        placeholder="Phone"
                        value={formData.phone}
                        onChange={(e) => setFormData(p => ({ ...p, phone: e.target.value }))}
                        data-testid="quote-phone"
                      />
                    </div>
                    <Textarea
                      placeholder="Tell us about your project — store size, number of display cabinets, special requirements..."
                      rows={3}
                      value={formData.message}
                      onChange={(e) => setFormData(p => ({ ...p, message: e.target.value }))}
                      data-testid="quote-message"
                    />
                    <div className="flex gap-3">
                      <Button
                        type="submit"
                        disabled={submitting}
                        className="bg-[hsl(var(--primary))] text-[hsl(var(--primary-foreground))]"
                        data-testid="quote-submit-btn"
                      >
                        {submitting ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : <Send className="mr-2 h-4 w-4" />}
                        {submitting ? 'Sending...' : 'Send Quote Request'}
                      </Button>
                      <Button
                        type="button"
                        variant="ghost"
                        onClick={() => setShowQuoteForm(false)}
                        data-testid="quote-cancel-btn"
                      >
                        Cancel
                      </Button>
                    </div>
                  </form>
                </div>
              )}

              {/* Success Message */}
              {quoteSubmitted && (
                <div className="border border-green-500/30 bg-green-50 dark:bg-green-950/20 rounded-xl p-5 text-center" data-testid="quote-success">
                  <CheckCircle2 className="h-8 w-8 text-green-600 mx-auto mb-2" />
                  <p className="text-sm font-semibold text-green-700 dark:text-green-400" style={{ fontFamily: 'Satoshi, system-ui' }}>
                    Quote Request Sent Successfully
                  </p>
                  <p className="text-xs text-green-600/80 dark:text-green-500/80 mt-1">
                    Our lighting consultants will contact you within 24 hours with a tailored proposal for {selectedProject.taggedFamilies.join(', ')} products.
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
