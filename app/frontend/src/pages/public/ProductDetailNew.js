import React, { useState, useEffect } from 'react';
import { Link, useParams } from 'react-router-dom';
import api from '../../lib/api';
import { Card, CardContent } from '../../components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../../components/ui/tabs';
import { Download, FileText, Box, ArrowRight } from 'lucide-react';

export default function ProductDetailNew() {
  const { brandSlug, categorySlug, productSlug } = useParams();
  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [selectedImage, setSelectedImage] = useState(0);

  useEffect(() => {
    loadProduct();
  }, [brandSlug, categorySlug, productSlug]);

  const loadProduct = async () => {
    try {
      const data = await api.get(`/public/products/${brandSlug}/${categorySlug}/${productSlug}`);
      setProduct(data);
    } catch (err) {
      console.error('Failed to load product:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="w-10 h-10 border-2 border-black border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  if (!product) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold mb-2">Product not found</h1>
          <Link to={`/products/${brandSlug}/${categorySlug}`} className="text-blue-600 hover:underline">
            Back to category
          </Link>
        </div>
      </div>
    );
  }

  const images = product.gallery_images || [product.main_image];
  const specs = product.specs || {};
  const downloads = product.downloads || {};

  return (
    <div className="min-h-screen bg-white pt-[72px]">
      {/* Breadcrumb */}
      <section className="border-b border-gray-200 py-4">
        <div className="max-w-[1600px] mx-auto px-6 sm:px-8 lg:px-12">
          <div className="flex items-center gap-2 text-sm text-gray-500">
            <Link to="/products" className="hover:text-black">Products</Link>
            <span>/</span>
            <Link to={`/products/${brandSlug}`} className="hover:text-black capitalize">
              {brandSlug.replace(/-/g, ' ')}
            </Link>
            <span>/</span>
            <Link to={`/products/${brandSlug}/${categorySlug}`} className="hover:text-black capitalize">
              {categorySlug.replace(/-/g, ' ')}
            </Link>
            <span>/</span>
            <span className="text-black">{product.name}</span>
          </div>
        </div>
      </section>

      {/* Product Hero */}
      <section className="py-12">
        <div className="max-w-[1600px] mx-auto px-6 sm:px-8 lg:px-12">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-12">
            {/* Image Gallery */}
            <div>
              {/* Main Image */}
              <div className="aspect-square bg-gray-100 mb-4 overflow-hidden">
                <img
                  src={images[selectedImage]}
                  alt={product.name}
                  className="w-full h-full object-cover"
                />
              </div>
              
              {/* Thumbnail Gallery */}
              {images.length > 1 && (
                <div className="grid grid-cols-4 gap-2">
                  {images.map((img, idx) => (
                    <button
                      key={idx}
                      onClick={() => setSelectedImage(idx)}
                      className={`aspect-square overflow-hidden border-2 transition-all ${
                        selectedImage === idx ? 'border-black' : 'border-gray-200 hover:border-gray-400'
                      }`}
                    >
                      <img src={img} alt={`View ${idx + 1}`} className="w-full h-full object-cover" />
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* Product Info */}
            <div>
              <h1 className="font-display text-4xl font-bold mb-4">{product.name}</h1>
              <p className="text-xl text-gray-600 mb-8">{product.tagline}</p>
              <p className="text-gray-700 leading-relaxed mb-8">{product.description}</p>

              {/* Quick Specs */}
              <div className="grid grid-cols-2 gap-4 mb-8 p-6 bg-gray-50">
                {specs.power && (
                  <div>
                    <p className="text-xs uppercase tracking-wider text-gray-500 mb-1">Power</p>
                    <p className="font-mono text-sm font-semibold">{specs.power}</p>
                  </div>
                )}
                {specs.cct && (
                  <div>
                    <p className="text-xs uppercase tracking-wider text-gray-500 mb-1">CCT</p>
                    <p className="font-mono text-sm font-semibold">{specs.cct}</p>
                  </div>
                )}
                {specs.cri && (
                  <div>
                    <p className="text-xs uppercase tracking-wider text-gray-500 mb-1">CRI</p>
                    <p className="font-mono text-sm font-semibold">CRI {specs.cri}</p>
                  </div>
                )}
                {specs.ip_rating && (
                  <div>
                    <p className="text-xs uppercase tracking-wider text-gray-500 mb-1">IP Rating</p>
                    <p className="font-mono text-sm font-semibold">{specs.ip_rating}</p>
                  </div>
                )}
              </div>

              {/* CTA Buttons */}
              <div className="flex flex-col sm:flex-row gap-4">
                <a
                  href="mailto:info@lumibright.co.uk"
                  className="flex-1 px-6 py-3 bg-black text-white text-center font-semibold rounded hover:bg-gray-800 transition-colors"
                >
                  Request Quote
                </a>
                {downloads.datasheet_pdf && (
                  <a
                    href={downloads.datasheet_pdf}
                    className="flex-1 px-6 py-3 border-2 border-black text-black text-center font-semibold rounded hover:bg-black hover:text-white transition-colors flex items-center justify-center gap-2"
                  >
                    <Download className="w-4 h-4" />
                    Datasheet
                  </a>
                )}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Detailed Specifications */}
      <section className="py-12 bg-gray-50">
        <div className="max-w-[1600px] mx-auto px-6 sm:px-8 lg:px-12">
          <Tabs defaultValue="specs" className="w-full">
            <TabsList className="mb-8">
              <TabsTrigger value="specs">Technical Specifications</TabsTrigger>
              <TabsTrigger value="downloads">Downloads</TabsTrigger>
              {product.related_products?.length > 0 && (
                <TabsTrigger value="related">Related Products</TabsTrigger>
              )}
            </TabsList>

            {/* Technical Specifications Tab */}
            <TabsContent value="specs">
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                {/* Electricals */}
                {(specs.light_source || specs.power || specs.voltage) && (
                  <Card>
                    <CardContent className="p-6">
                      <h3 className="font-display text-xl font-bold mb-4">Electricals</h3>
                      <table className="w-full text-sm">
                        <tbody>
                          {specs.light_source && (
                            <tr className="border-b border-gray-200">
                              <td className="py-3 text-gray-600">Light Source</td>
                              <td className="py-3 font-mono font-semibold text-right">{specs.light_source}</td>
                            </tr>
                          )}
                          {specs.power && (
                            <tr className="border-b border-gray-200">
                              <td className="py-3 text-gray-600">Power</td>
                              <td className="py-3 font-mono font-semibold text-right">{specs.power}</td>
                            </tr>
                          )}
                          {specs.voltage && (
                            <tr className="border-b border-gray-200">
                              <td className="py-3 text-gray-600">Voltage</td>
                              <td className="py-3 font-mono font-semibold text-right">{specs.voltage}</td>
                            </tr>
                          )}
                          {specs.dimming_method && (
                            <tr className="border-b border-gray-200">
                              <td className="py-3 text-gray-600">Dimming</td>
                              <td className="py-3 font-mono font-semibold text-right">{specs.dimming_method}</td>
                            </tr>
                          )}
                          {specs.class && (
                            <tr>
                              <td className="py-3 text-gray-600">Class</td>
                              <td className="py-3 font-mono font-semibold text-right">{specs.class}</td>
                            </tr>
                          )}
                        </tbody>
                      </table>
                    </CardContent>
                  </Card>
                )}

                {/* Light Engine */}
                {(specs.cri || specs.cct || specs.led_lm) && (
                  <Card>
                    <CardContent className="p-6">
                      <h3 className="font-display text-xl font-bold mb-4">Light Engine</h3>
                      <table className="w-full text-sm">
                        <tbody>
                          {specs.cri && (
                            <tr className="border-b border-gray-200">
                              <td className="py-3 text-gray-600">CRI</td>
                              <td className="py-3 font-mono font-semibold text-right">CRI {specs.cri}</td>
                            </tr>
                          )}
                          {specs.cct && (
                            <tr className="border-b border-gray-200">
                              <td className="py-3 text-gray-600">CCT</td>
                              <td className="py-3 font-mono font-semibold text-right">{specs.cct}</td>
                            </tr>
                          )}
                          {specs.led_lm && (
                            <tr className="border-b border-gray-200">
                              <td className="py-3 text-gray-600">LED Output</td>
                              <td className="py-3 font-mono font-semibold text-right">{specs.led_lm}</td>
                            </tr>
                          )}
                          {specs.efficacy && (
                            <tr className="border-b border-gray-200">
                              <td className="py-3 text-gray-600">Efficacy</td>
                              <td className="py-3 font-mono font-semibold text-right">{specs.efficacy}</td>
                            </tr>
                          )}
                          {specs.beam_angle && (
                            <tr>
                              <td className="py-3 text-gray-600">Beam Angle</td>
                              <td className="py-3 font-mono font-semibold text-right">{specs.beam_angle}</td>
                            </tr>
                          )}
                        </tbody>
                      </table>
                    </CardContent>
                  </Card>
                )}

                {/* Design & Physical */}
                {(specs.finishing_colour || specs.dimensions || specs.material) && (
                  <Card>
                    <CardContent className="p-6">
                      <h3 className="font-display text-xl font-bold mb-4">Design & Physical</h3>
                      <table className="w-full text-sm">
                        <tbody>
                          {specs.finishing_colour && (
                            <tr className="border-b border-gray-200">
                              <td className="py-3 text-gray-600">Finishing Colour</td>
                              <td className="py-3 font-mono font-semibold text-right">{specs.finishing_colour}</td>
                            </tr>
                          )}
                          {specs.dimensions && (
                            <tr className="border-b border-gray-200">
                              <td className="py-3 text-gray-600">Dimensions</td>
                              <td className="py-3 font-mono font-semibold text-right">{specs.dimensions}</td>
                            </tr>
                          )}
                          {specs.material && (
                            <tr className="border-b border-gray-200">
                              <td className="py-3 text-gray-600">Material</td>
                              <td className="py-3 font-mono font-semibold text-right">{specs.material}</td>
                            </tr>
                          )}
                          {specs.weight && (
                            <tr className="border-b border-gray-200">
                              <td className="py-3 text-gray-600">Weight</td>
                              <td className="py-3 font-mono font-semibold text-right">{specs.weight}</td>
                            </tr>
                          )}
                          {specs.ip_rating && (
                            <tr className="border-b border-gray-200">
                              <td className="py-3 text-gray-600">IP Rating</td>
                              <td className="py-3 font-mono font-semibold text-right">{specs.ip_rating}</td>
                            </tr>
                          )}
                          {specs.ik_rating && (
                            <tr>
                              <td className="py-3 text-gray-600">IK Rating</td>
                              <td className="py-3 font-mono font-semibold text-right">{specs.ik_rating}</td>
                            </tr>
                          )}
                        </tbody>
                      </table>
                    </CardContent>
                  </Card>
                )}

                {/* Certifications & Warranty */}
                {(specs.certificates || specs.warranty) && (
                  <Card>
                    <CardContent className="p-6">
                      <h3 className="font-display text-xl font-bold mb-4">Certifications & Warranty</h3>
                      <table className="w-full text-sm">
                        <tbody>
                          {specs.certificates && (
                            <tr className="border-b border-gray-200">
                              <td className="py-3 text-gray-600">Certificates</td>
                              <td className="py-3 font-mono font-semibold text-right">
                                {Array.isArray(specs.certificates) ? specs.certificates.join(', ') : specs.certificates}
                              </td>
                            </tr>
                          )}
                          {specs.warranty && (
                            <tr className="border-b border-gray-200">
                              <td className="py-3 text-gray-600">Warranty</td>
                              <td className="py-3 font-mono font-semibold text-right">{specs.warranty}</td>
                            </tr>
                          )}
                          {specs.lifespan && (
                            <tr>
                              <td className="py-3 text-gray-600">Lifespan</td>
                              <td className="py-3 font-mono font-semibold text-right">{specs.lifespan}</td>
                            </tr>
                          )}
                        </tbody>
                      </table>
                    </CardContent>
                  </Card>
                )}
              </div>
            </TabsContent>

            {/* Downloads Tab */}
            <TabsContent value="downloads">
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                {downloads.datasheet_pdf && (
                  <a href={downloads.datasheet_pdf} className="flex items-center gap-3 p-4 border border-gray-200 hover:border-black hover:shadow-lg transition-all">
                    <FileText className="w-8 h-8 text-gray-400" />
                    <div>
                      <p className="font-semibold text-sm">Product Datasheet</p>
                      <p className="text-xs text-gray-500">PDF</p>
                    </div>
                  </a>
                )}
                {downloads.ies_files && (
                  <a href={downloads.ies_files[0]} className="flex items-center gap-3 p-4 border border-gray-200 hover:border-black hover:shadow-lg transition-all">
                    <Download className="w-8 h-8 text-gray-400" />
                    <div>
                      <p className="font-semibold text-sm">IES Files</p>
                      <p className="text-xs text-gray-500">Photometric data</p>
                    </div>
                  </a>
                )}
                {downloads.ldt_files && (
                  <a href={downloads.ldt_files[0]} className="flex items-center gap-3 p-4 border border-gray-200 hover:border-black hover:shadow-lg transition-all">
                    <Download className="w-8 h-8 text-gray-400" />
                    <div>
                      <p className="font-semibold text-sm">LDT Files</p>
                      <p className="text-xs text-gray-500">EULUMDAT format</p>
                    </div>
                  </a>
                )}
                {downloads["3d_models"]?.revit && (
                  <a href={downloads["3d_models"].revit} className="flex items-center gap-3 p-4 border border-gray-200 hover:border-black hover:shadow-lg transition-all">
                    <Box className="w-8 h-8 text-gray-400" />
                    <div>
                      <p className="font-semibold text-sm">Revit Model</p>
                      <p className="text-xs text-gray-500">3D BIM</p>
                    </div>
                  </a>
                )}
                {downloads.dwg_files && (
                  <a href={downloads.dwg_files} className="flex items-center gap-3 p-4 border border-gray-200 hover:border-black hover:shadow-lg transition-all">
                    <FileText className="w-8 h-8 text-gray-400" />
                    <div>
                      <p className="font-semibold text-sm">Technical Drawing</p>
                      <p className="text-xs text-gray-500">DWG/CAD</p>
                    </div>
                  </a>
                )}
              </div>
            </TabsContent>

            {/* Related Products Tab */}
            {product.related_products?.length > 0 && (
              <TabsContent value="related">
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
                  {product.related_products.map(related => (
                    <Link
                      key={related.slug}
                      to={`/products/${brandSlug}/${categorySlug}/${related.slug}`}
                      className="group"
                    >
                      <Card className="overflow-hidden hover:shadow-xl transition-shadow">
                        <div className="aspect-square bg-gray-100 overflow-hidden">
                          <img
                            src={related.main_image || 'https://images.unsplash.com/photo-1565373679270-5dd8e87be067?w=400&q=90'}
                            alt={related.name}
                            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                          />
                        </div>
                        <CardContent className="p-4">
                          <h4 className="font-display text-sm font-semibold group-hover:text-gray-600 transition-colors">
                            {related.name}
                          </h4>
                          {related.specs?.power && (
                            <p className="text-xs font-mono text-gray-500 mt-1">{related.specs.power}</p>
                          )}
                        </CardContent>
                      </Card>
                    </Link>
                  ))}
                </div>
              </TabsContent>
            )}
          </Tabs>
        </div>
      </section>
    </div>
  );
}
