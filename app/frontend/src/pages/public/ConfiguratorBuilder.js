import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { ChevronLeft, Download, Mail, Check, Lightbulb } from 'lucide-react';
import SEO, { generateBreadcrumbSchema } from '../../components/SEO';

export default function ConfiguratorBuilder() {
  const { familyId: roomType } = useParams();
  const navigate = useNavigate();
  
  const [step, setStep] = useState(1);
  const [config, setConfig] = useState({
    roomType,
    roomSize: { length: '', width: '', height: '' },
    usage: '',
    luxLevel: '',
    colorTemp: '',
    dimming: false,
    sensors: false
  });
  
  const [recommendations, setRecommendations] = useState([]);
  const [quote, setQuote] = useState(null);

  const roomDetails = {
    office: { name: 'Office & Workplace', luxRange: '300-500', defaultCCT: '4000K' },
    retail: { name: 'Retail & Showroom', luxRange: '500-1000', defaultCCT: '3000K' },
    hospitality: { name: 'Hospitality & Restaurant', luxRange: '200-300', defaultCCT: '2700K' },
    residential: { name: 'Residential', luxRange: '150-300', defaultCCT: '3000K' },
    hotel: { name: 'Hotels & Luxury', luxRange: '200-400', defaultCCT: '2700K' },
    industrial: { name: 'Industrial & Warehouse', luxRange: '200-400', defaultCCT: '5000K' }
  };

  const currentRoom = roomDetails[roomType] || roomDetails.office;

  const generateRecommendations = () => {
    const area = parseFloat(config.roomSize.length) * parseFloat(config.roomSize.width);
    const luxTarget = parseInt(config.luxLevel) || 400;
    const requiredLumens = area * luxTarget;
    
    const products = [];

    // Ambient lighting
    const fixturesNeeded = Math.ceil(area / 12);
    products.push({
      id: 'p1',
      name: 'LUMIINDOOR Linear Pro 40W',
      category: 'Ambient',
      quantity: fixturesNeeded,
      lumens: 4200,
      power: 40,
      cct: config.colorTemp || '4000K',
      price: 185,
      image: '/innovation-led-profile.png',
      specs: { cri: '90+', beam: '120°' }
    });

    // Task/Accent based on room type
    if (roomType === 'office' || roomType === 'retail') {
      products.push({
        id: 'p2',
        name: 'LUMIINDOOR Task Light 12W',
        category: 'Task',
        quantity: Math.ceil(area / 15),
        lumens: 1200,
        power: 12,
        cct: config.colorTemp || '4000K',
        price: 75,
        image: '/innovation-collection.png',
        specs: { cri: '90+', beam: '60°' }
      });
    }

    // Control system
    if (config.dimming || config.sensors) {
      products.push({
        id: 'c1',
        name: 'LUMICONTROL Smart System',
        category: 'Control',
        quantity: 1,
        lumens: 0,
        power: 0,
        cct: '-',
        price: config.sensors ? 850 : 450,
        image: '/innovation-collection.png',
        specs: { features: config.sensors ? 'DALI-2, Sensors' : 'DALI-2, Dimming' }
      });
    }

    return products;
  };

  const calculateQuote = (products) => {
    const subtotal = products.reduce((sum, p) => sum + (p.price * p.quantity), 0);
    const totalPower = products.reduce((sum, p) => sum + (p.power * p.quantity), 0) / 1000;
    const annualEnergyCost = totalPower * 2500 * 0.15;
    
    return {
      subtotal,
      tax: subtotal * 0.20,
      total: subtotal * 1.20,
      totalPower,
      annualEnergyCost,
      energySavings: annualEnergyCost * 0.65,
      paybackPeriod: (subtotal * 1.20) / (annualEnergyCost * 0.65),
      co2Reduction: totalPower * 2500 * 0.5
    };
  };

  const nextStep = () => {
    if (step === 2) {
      const recs = generateRecommendations();
      setRecommendations(recs);
      setQuote(calculateQuote(recs));
    }
    setStep(step + 1);
  };

  const prevStep = () => setStep(step - 1);
  const updateConfig = (field, value) => setConfig(prev => ({ ...prev, [field]: value }));

  const exportQuote = () => {
    const content = `LUMIBRIGHT LIGHTING CONFIGURATION\n\nRoom: ${currentRoom.name}\nSize: ${config.roomSize.length}m x ${config.roomSize.width}m\n\nPRODUCTS:\n${recommendations.map(p => `${p.quantity}x ${p.name} - $${p.price * p.quantity}`).join('\n')}\n\nTotal: $${quote.total.toFixed(2)}`;
    const blob = new Blob([content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `lumibright-quote-${Date.now()}.txt`;
    a.click();
  };

  const BASE_URL = process.env.REACT_APP_BACKEND_URL || '';

  return (
    <div className="min-h-screen bg-gray-50 pt-[72px]">
      <SEO
        title={`${currentRoom.name} Configurator`}
        description={`Design your ${currentRoom.name.toLowerCase()} lighting layout. Select fixtures, calculate spacing and export your lighting plan.`}
        type="website"
        schema={generateBreadcrumbSchema([
          { name: 'Home', url: `${BASE_URL}/` },
          { name: 'Configurator', url: `${BASE_URL}/configurator` },
          { name: currentRoom.name, url: `${BASE_URL}/configurator/${roomType}` },
        ])}
      />
      {/* Progress Header */}
      <div className="bg-white border-b sticky top-[72px] z-10">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between mb-4">
            <button onClick={() => navigate('/configurator')} className="flex items-center gap-2 text-sm hover:text-black">
              <ChevronLeft className="w-4 h-4" />BACK
            </button>
            <div className="text-sm font-semibold uppercase">{currentRoom.name}</div>
          </div>
          <div className="flex gap-2">
            {[1,2,3].map(s => (
              <div key={s} className="flex-1 h-1 bg-gray-200 rounded-full">
                <div className="h-full bg-black transition-all" style={{width: step>=s?'100%':'0%'}} />
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="max-w-5xl mx-auto px-6 py-12">
        {step === 1 && (
          <div className="space-y-8">
            <div className="text-center mb-12">
              <h2 className="text-4xl uppercase mb-4" style={{fontFamily:'Satoshi,system-ui',letterSpacing:'-0.015em'}}>
                <span style={{fontWeight:400}}>TELL US </span><span style={{fontWeight:700}}>ABOUT YOUR SPACE</span>
              </h2>
            </div>
            <div className="bg-white p-8 rounded-lg space-y-6">
              <div>
                <label className="block text-sm font-semibold uppercase mb-4">Room Dimensions (meters)</label>
                <div className="grid grid-cols-3 gap-4">
                  <input type="number" placeholder="Length" value={config.roomSize.length} onChange={e=>updateConfig('roomSize',{...config.roomSize,length:e.target.value})} className="px-4 py-3 border border-gray-300 focus:outline-none focus:border-black" />
                  <input type="number" placeholder="Width" value={config.roomSize.width} onChange={e=>updateConfig('roomSize',{...config.roomSize,width:e.target.value})} className="px-4 py-3 border border-gray-300 focus:outline-none focus:border-black" />
                  <input type="number" placeholder="Height" value={config.roomSize.height} onChange={e=>updateConfig('roomSize',{...config.roomSize,height:e.target.value})} className="px-4 py-3 border border-gray-300 focus:outline-none focus:border-black" />
                </div>
              </div>
              <div>
                <label className="block text-sm font-semibold uppercase mb-4">Target Lux Level</label>
                <p className="text-xs text-gray-500 mb-4">Recommended: {currentRoom.luxRange} lux</p>
                <input type="number" placeholder="e.g., 400" value={config.luxLevel} onChange={e=>updateConfig('luxLevel',e.target.value)} className="w-full px-4 py-3 border border-gray-300 focus:outline-none focus:border-black" />
              </div>
              <div>
                <label className="block text-sm font-semibold uppercase mb-4">Color Temperature</label>
                <div className="grid grid-cols-4 gap-3">
                  {['2700K','3000K','4000K','5000K'].map(cct=>(
                    <button key={cct} onClick={()=>updateConfig('colorTemp',cct)} className={`px-4 py-3 border-2 ${config.colorTemp===cct?'border-black bg-black text-white':'border-gray-300 hover:border-black'}`}>{cct}</button>
                  ))}
                </div>
              </div>
              <div className="space-y-3 pt-4 border-t">
                <label className="flex items-center gap-3">
                  <input type="checkbox" checked={config.dimming} onChange={e=>updateConfig('dimming',e.target.checked)} className="w-5 h-5" />
                  <span className="text-sm font-medium">Include Dimming Control</span>
                </label>
                <label className="flex items-center gap-3">
                  <input type="checkbox" checked={config.sensors} onChange={e=>updateConfig('sensors',e.target.checked)} className="w-5 h-5" />
                  <span className="text-sm font-medium">Include Motion & Daylight Sensors</span>
                </label>
              </div>
            </div>
            <div className="flex justify-end">
              <button onClick={nextStep} disabled={!config.roomSize.length||!config.roomSize.width||!config.luxLevel} className="px-12 py-4 bg-black text-white hover:bg-gray-800 disabled:bg-gray-300 uppercase text-sm">Generate Recommendations</button>
            </div>
          </div>
        )}

        {step===2 && recommendations.length>0 && (
          <div className="space-y-8">
            <div className="text-center mb-12">
              <div className="inline-flex items-center gap-2 px-4 py-2 bg-green-50 text-green-700 rounded-full mb-4">
                <Lightbulb className="w-4 h-4" /><span className="text-xs uppercase font-semibold">AI-POWERED</span>
              </div>
              <h2 className="text-4xl uppercase mb-4" style={{fontFamily:'Satoshi,system-ui',letterSpacing:'-0.015em'}}>
                <span style={{fontWeight:400}}>YOUR CUSTOM </span><span style={{fontWeight:700}}>SOLUTION</span>
              </h2>
            </div>
            <div className="space-y-4">
              {recommendations.map(p=>(
                <div key={p.id} className="bg-white p-6 rounded-lg flex items-center gap-6">
                  <img src={p.image} alt={p.name} className="w-24 h-24 object-cover" />
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <h3 className="text-lg font-semibold">{p.name}</h3>
                      <span className="px-3 py-1 bg-gray-100 text-xs uppercase">{p.category}</span>
                    </div>
                    <div className="flex gap-4 text-sm text-gray-600">
                      {p.lumens>0&&<span>{p.lumens} lm</span>}
                      {p.power>0&&<span>{p.power}W</span>}
                      <span>{p.cct}</span>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-bold">${p.price*p.quantity}</div>
                    <div className="text-sm text-gray-500">{p.quantity}x ${p.price}</div>
                  </div>
                </div>
              ))}
            </div>
            <div className="flex justify-between">
              <button onClick={prevStep} className="px-8 py-4 border-2 border-black hover:bg-black hover:text-white uppercase text-sm">Back</button>
              <button onClick={nextStep} className="px-12 py-4 bg-black text-white hover:bg-gray-800 uppercase text-sm">Get Quote</button>
            </div>
          </div>
        )}

        {step===3 && quote && (
          <div className="space-y-8">
            <div className="text-center mb-12">
              <div className="w-16 h-16 bg-green-500 rounded-full flex items-center justify-center mx-auto mb-4">
                <Check className="w-8 h-8 text-white" />
              </div>
              <h2 className="text-4xl uppercase mb-4" style={{fontFamily:'Satoshi,system-ui',letterSpacing:'-0.015em'}}>
                <span style={{fontWeight:400}}>YOUR </span><span style={{fontWeight:700}}>QUOTE</span>
              </h2>
            </div>
            <div className="bg-white p-8 rounded-lg">
              <div className="border-b pb-6 mb-6">
                <div className="flex justify-between mb-2"><span>Subtotal</span><span className="text-lg font-semibold">${quote.subtotal.toFixed(2)}</span></div>
                <div className="flex justify-between"><span>Tax (20%)</span><span className="text-lg font-semibold">${quote.tax.toFixed(2)}</span></div>
              </div>
              <div className="flex justify-between items-center mb-8">
                <span className="text-xl font-bold uppercase">Total</span>
                <span className="text-4xl font-bold">${quote.total.toFixed(2)}</span>
              </div>
              <div className="bg-green-50 p-6 rounded-lg">
                <h4 className="text-sm font-semibold uppercase mb-4">Energy & Sustainability</h4>
                <div className="grid grid-cols-2 gap-4">
                  <div><div className="text-2xl font-bold text-green-700">${quote.annualEnergyCost.toFixed(0)}</div><div className="text-xs">Annual Energy Cost</div></div>
                  <div><div className="text-2xl font-bold text-green-700">${quote.energySavings.toFixed(0)}</div><div className="text-xs">Annual Savings</div></div>
                  <div><div className="text-2xl font-bold text-green-700">{quote.paybackPeriod.toFixed(1)} yrs</div><div className="text-xs">Payback Period</div></div>
                  <div><div className="text-2xl font-bold text-green-700">{quote.co2Reduction.toFixed(0)}kg</div><div className="text-xs">CO₂ Reduction/Year</div></div>
                </div>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <button onClick={exportQuote} className="flex items-center justify-center gap-3 px-8 py-4 border-2 border-black hover:bg-black hover:text-white uppercase text-sm">
                <Download className="w-5 h-5" />Download Quote
              </button>
              <a href={`mailto:info@lumibright.co.uk?subject=Quote Request - ${currentRoom.name}`} className="flex items-center justify-center gap-3 px-8 py-4 bg-black text-white hover:bg-gray-800 uppercase text-sm">
                <Mail className="w-5 h-5" />Request Quote
              </a>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
