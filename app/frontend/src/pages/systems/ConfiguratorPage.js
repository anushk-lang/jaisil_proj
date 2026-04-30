import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Skeleton } from '../../components/ui/skeleton';
import ConfiguratorShell from '../../components/systems/ConfiguratorShell';
import ModularConfiguratorShell from '../../components/systems/ModularConfiguratorShell';
import SEO, { generateBreadcrumbSchema } from '../../components/SEO';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

const MODULAR_FAMILIES = ['BRAID', 'BISTRO', 'ELEMENT', 'MODULAR-EVO'];

export default function ConfiguratorPage() {
  const { familyName } = useParams();
  const navigate = useNavigate();
  const [systemData, setSystemData] = useState(null);
  const [loading, setLoading] = useState(true);

  const isModular = MODULAR_FAMILIES.includes((familyName || '').toUpperCase());

  useEffect(() => {
    const fetchData = async () => {
      try {
        const url = isModular
          ? `${BACKEND_URL}/api/systems/families/${familyName}`
          : `${BACKEND_URL}/api/systems/families/${familyName}?category=MAGNETIC%20LIGHT`;
        const res = await fetch(url);
        if (res.ok) setSystemData(await res.json());
      } catch (err) {
        console.error('Failed to fetch system data:', err);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [familyName, isModular]);

  if (loading) {
    return (
      <div className="min-h-screen bg-white flex items-center justify-center">
        <div className="space-y-3 text-center">
          <Skeleton className="h-8 w-64 mx-auto" />
          <Skeleton className="h-4 w-40 mx-auto" />
        </div>
      </div>
    );
  }

  if (!systemData) {
    return (
      <div className="min-h-screen bg-white flex items-center justify-center">
        <p className="text-muted-foreground">System family not found.</p>
      </div>
    );
  }

  const Shell = isModular ? ModularConfiguratorShell : ConfiguratorShell;

  return (
    <>
      <SEO
        title={`${familyName?.replace(/-/g, ' ').toUpperCase() || 'System'} Configurator`}
        description={`Configure your ${familyName?.replace(/-/g, ' ') || ''} lighting system. Select fixtures, drivers and accessories.`}
        type="website"
        schema={generateBreadcrumbSchema([
          { name: 'Home', url: `${BACKEND_URL}/` },
          { name: 'Systems', url: `${BACKEND_URL}/systems` },
          { name: familyName?.replace(/-/g, ' ').toUpperCase() || 'System', url: `${BACKEND_URL}/systems/${familyName}` },
          { name: 'Configure', url: `${BACKEND_URL}/systems/${familyName}/configure` },
        ])}
      />
      <Shell
        familyData={systemData}
        onBack={() => navigate(`/systems/${familyName}`)}
      />
    </>
  );
}
