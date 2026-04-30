import React from 'react';
import { useParams } from 'react-router-dom';
import { getCollectionSlug } from '../../utils/productUrl';
import ProductDetailPageProfessional from '../public/ProductDetailPageProfessional';

/**
 * PIMFamilyBridge: Renders ProductDetailPageProfessional for a specific product
 * within a PIM family. Route: /:collection/:family/:productId
 */
export default function PIMFamilyBridge() {
  const { collection, family, productId } = useParams();
  const dbCollection = getCollectionSlug(collection);

  return <ProductDetailPageProfessional productIdOverride={productId} pimContext={{ collection: dbCollection, family }} />;
}
