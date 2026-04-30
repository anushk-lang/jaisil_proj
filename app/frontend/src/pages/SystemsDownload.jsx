import React from 'react';
import { Download, FileSpreadsheet, CheckCircle, AlertCircle } from 'lucide-react';

export default function SystemsDownload() {
  const handleDownload = () => {
    window.location.href = '/LUMIBRIGHT_SYSTEMS_LOGIC_DETAILED.xlsx';
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100 py-12 px-4">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="bg-white rounded-2xl shadow-xl p-8 mb-6">
          <div className="flex items-center gap-4 mb-6">
            <div className="p-4 bg-blue-100 rounded-xl">
              <FileSpreadsheet className="w-8 h-8 text-blue-600" />
            </div>
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                Systems Logic - Detailed Analysis
              </h1>
              <p className="text-gray-600 mt-1">
                Comprehensive Excel report with current state & best practices
              </p>
            </div>
          </div>

          {/* Download Button */}
          <button
            onClick={handleDownload}
            className="w-full bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 text-white font-semibold py-4 px-6 rounded-xl flex items-center justify-center gap-3 transition-all transform hover:scale-[1.02] shadow-lg"
          >
            <Download className="w-6 h-6" />
            <span className="text-lg">Download Excel File (One Click)</span>
          </button>

          <p className="text-sm text-gray-500 mt-3 text-center">
            File: LUMIBRIGHT_SYSTEMS_LOGIC_DETAILED.xlsx • Generated: {new Date().toLocaleDateString()}
          </p>
        </div>

        {/* What's Included */}
        <div className="bg-white rounded-2xl shadow-xl p-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-6">What's Included</h2>
          
          <div className="space-y-4">
            <div className="flex items-start gap-4 p-4 bg-green-50 rounded-xl">
              <CheckCircle className="w-6 h-6 text-green-600 flex-shrink-0 mt-0.5" />
              <div>
                <h3 className="font-semibold text-gray-900">Sheet 1: Current State</h3>
                <p className="text-gray-600 text-sm mt-1">
                  All 951 system families with completeness scores, component counts, and identified issues
                </p>
              </div>
            </div>

            <div className="flex items-start gap-4 p-4 bg-blue-50 rounded-xl">
              <CheckCircle className="w-6 h-6 text-blue-600 flex-shrink-0 mt-0.5" />
              <div>
                <h3 className="font-semibold text-gray-900">Sheet 2: Best Practices</h3>
                <p className="text-gray-600 text-sm mt-1">
                  Component type definitions, identification logic, and industry best practices for each category
                </p>
              </div>
            </div>

            <div className="flex items-start gap-4 p-4 bg-orange-50 rounded-xl">
              <AlertCircle className="w-6 h-6 text-orange-600 flex-shrink-0 mt-0.5" />
              <div>
                <h3 className="font-semibold text-gray-900">Sheet 3: Recommended Fixes</h3>
                <p className="text-gray-600 text-sm mt-1">
                  539 high-priority issues identified with specific action items and estimated resolution time
                </p>
              </div>
            </div>

            <div className="flex items-start gap-4 p-4 bg-purple-50 rounded-xl">
              <CheckCircle className="w-6 h-6 text-purple-600 flex-shrink-0 mt-0.5" />
              <div>
                <h3 className="font-semibold text-gray-900">Sheet 4: Implementation Guide</h3>
                <p className="text-gray-600 text-sm mt-1">
                  10-step roadmap with timeline, task assignments, and deliverables for systems rollout
                </p>
              </div>
            </div>

            <div className="flex items-start gap-4 p-4 bg-indigo-50 rounded-xl">
              <CheckCircle className="w-6 h-6 text-indigo-600 flex-shrink-0 mt-0.5" />
              <div>
                <h3 className="font-semibold text-gray-900">Sheet 5: Data Schema</h3>
                <p className="text-gray-600 text-sm mt-1">
                  Complete field definitions with data types, examples, and purpose for proper implementation
                </p>
              </div>
            </div>

            <div className="flex items-start gap-4 p-4 bg-gray-50 rounded-xl">
              <CheckCircle className="w-6 h-6 text-gray-600 flex-shrink-0 mt-0.5" />
              <div>
                <h3 className="font-semibold text-gray-900">Sheet 6: Summary Dashboard</h3>
                <p className="text-gray-600 text-sm mt-1">
                  Key metrics and statistics for quick executive overview
                </p>
              </div>
            </div>
          </div>

          {/* Key Statistics */}
          <div className="mt-8 grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="bg-gradient-to-br from-blue-50 to-blue-100 p-4 rounded-xl text-center">
              <div className="text-3xl font-bold text-blue-700">951</div>
              <div className="text-sm text-blue-600 mt-1">Total Families</div>
            </div>
            <div className="bg-gradient-to-br from-orange-50 to-orange-100 p-4 rounded-xl text-center">
              <div className="text-3xl font-bold text-orange-700">539</div>
              <div className="text-sm text-orange-600 mt-1">High Priority Fixes</div>
            </div>
            <div className="bg-gradient-to-br from-purple-50 to-purple-100 p-4 rounded-xl text-center">
              <div className="text-3xl font-bold text-purple-700">40K+</div>
              <div className="text-sm text-purple-600 mt-1">Products Analyzed</div>
            </div>
            <div className="bg-gradient-to-br from-green-50 to-green-100 p-4 rounded-xl text-center">
              <div className="text-3xl font-bold text-green-700">6</div>
              <div className="text-sm text-green-600 mt-1">Detailed Sheets</div>
            </div>
          </div>
        </div>

        {/* Next Steps */}
        <div className="bg-gradient-to-r from-blue-600 to-blue-700 rounded-2xl shadow-xl p-8 mt-6 text-white">
          <h2 className="text-2xl font-bold mb-4">Next Steps for Your Team</h2>
          <ol className="space-y-3 text-blue-50">
            <li className="flex items-start gap-3">
              <span className="font-bold bg-blue-500 w-6 h-6 rounded-full flex items-center justify-center flex-shrink-0 text-sm">1</span>
              <span>Download and share this file with your product and backend teams</span>
            </li>
            <li className="flex items-start gap-3">
              <span className="font-bold bg-blue-500 w-6 h-6 rounded-full flex items-center justify-center flex-shrink-0 text-sm">2</span>
              <span>Review "Sheet 3: Recommended Fixes" and prioritize high-priority issues</span>
            </li>
            <li className="flex items-start gap-3">
              <span className="font-bold bg-blue-500 w-6 h-6 rounded-full flex items-center justify-center flex-shrink-0 text-sm">3</span>
              <span>Use "Sheet 2: Best Practices" as reference for correct component tagging</span>
            </li>
            <li className="flex items-start gap-3">
              <span className="font-bold bg-blue-500 w-6 h-6 rounded-full flex items-center justify-center flex-shrink-0 text-sm">4</span>
              <span>Follow the 10-step implementation guide for systematic rollout</span>
            </li>
          </ol>
        </div>
      </div>
    </div>
  );
}
