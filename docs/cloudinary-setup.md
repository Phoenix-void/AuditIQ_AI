# Cloudinary Setup Guide

This document describes how to configure Cloudinary for public marketing and brand assets in the AuditIQ platform.

## Overview

Cloudinary is used for:
- **Public marketing assets**: Landing page images, hero graphics, testimonial avatars
- **Brand assets**: Logos, icons, social media graphics
- **CDN delivery**: Fast global content delivery for static assets

## Cloudinary Account Setup

### Step 1: Create Account

1. Go to [cloudinary.com](https://cloudinary.com)
2. Sign up for a free account
3. Verify your email address

### Step 2: Get Credentials

After account creation, navigate to **Dashboard** to find:
- **Cloud name**: Your unique cloud identifier
- **API Key**: Public API key
- **API Secret**: Private API secret (keep secure)

### Step 3: Configure Environment Variables

Add to your `.env` file:

```bash
# Cloudinary Configuration
CLOUDINARY_CLOUD_NAME=your-cloud-name
CLOUDINARY_API_KEY=your-api-key
CLOUDINARY_API_SECRET=your-api-secret
CLOUDINARY_UPLOAD_PRESET=auditiq_unsigned
```

## Asset Organization

### Folder Structure

```
cloudinary/
├── marketing/
│   ├── hero/
│   │   ├── dashboard-preview.png
│   │   └── value-proposition.svg
│   ├── testimonials/
│   │   ├── avatar-1.jpg
│   │   └── avatar-2.jpg
│   └── social-proof/
│       ├── brand-1.png
│       └── brand-2.png
├── brand/
│   ├── logo/
│   │   ├── logo-light.svg
│   │   └── logo-dark.svg
│   ├── icons/
│   │   ├── favicon.ico
│   │   └── apple-touch-icon.png
│   └── social/
│       ├── twitter.png
│       ├── linkedin.png
│       └── github.png
└── email/
    ├── header.png
    └── footer.png
```

### Naming Conventions

- Use kebab-case for all asset names
- Include version suffix for major changes: `logo-v2.svg`
- Use descriptive names: `dashboard-preview-dark.png` not `img1.png`

## Upload Strategies

### Option 1: Manual Upload (Dashboard)

1. Navigate to **Media Library** in Cloudinary dashboard
2. Create folders matching the structure above
3. Upload assets with appropriate transformations
4. Copy the delivery URL for use in code

### Option 2: API Upload (Programmatic)

```python
import cloudinary
import cloudinary.uploader

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
)

# Upload with transformations
result = cloudinary.uploader.upload(
    "path/to/image.png",
    folder="marketing/hero",
    public_id="dashboard-preview",
    overwrite=True,
    transformation=[
        {"width": 1200, "height": 800, "crop": "fill"},
        {"quality": "auto"},
        {"fetch_format": "auto"},
    ],
)
```

### Option 3: Unsigned Upload (Frontend)

For client-side uploads, use an upload preset:

```javascript
const widget = cloudinary.createUploadWidget(
    {
        cloudName: "your-cloud-name",
        uploadPreset: "auditiq_unsigned",
        folder: "marketing/uploads",
    },
    (error, result) => {
        if (!error && result && result.event === "success") {
            console.log("Upload successful:", result.info.secure_url);
        }
    }
);
```

## Transformation Best Practices

### Responsive Images

Use Cloudinary's responsive breakpoints:

```html
<img
    src="https://res.cloudinary.com/your-cloud-name/image/upload/c_fill,w_auto,dpr_auto,q_auto/v1/marketing/hero/dashboard-preview"
    alt="AuditIQ Dashboard Preview"
    loading="lazy"
/>
```

### Optimization

- **Auto format**: `f_auto` - serves WebP/AVIF when supported
- **Auto quality**: `q_auto` - optimal compression
- **Lazy loading**: `loading="lazy"` for below-fold images
- **Responsive**: `w_auto` for automatic width detection

### Common Transformations

```python
# Hero image
"c_fill,w_1200,h_800,q_auto,f_auto"

# Avatar (circular)
"c_thumb,g_face,w_200,h_200,r_max,q_auto,f_auto"

# Logo (preserve aspect)
"c_fit,w_300,q_auto,f_auto"

# Social icon
"c_fill,w_48,h_48,q_auto,f_auto"
```

## Security Considerations

1. **API Secret**: Never expose in frontend code
2. **Upload Presets**: Use unsigned presets for public uploads only
3. **Access Control**: Restrict folder access via Cloudinary's access control
4. **Delivery URLs**: Use `https://res.cloudinary.com/` for secure delivery
5. **Asset Deletion**: Implement cleanup for temporary uploads

## Integration with Frontend

### React Component Example

```tsx
import { CLOUDINARY_CLOUD_NAME } from "../config";

interface CloudinaryImageProps {
    publicId: string;
    alt: string;
    width?: number;
    height?: number;
}

export function CloudinaryImage({ publicId, alt, width, height }: CloudinaryImageProps) {
    const transformations = [
        "c_fill",
        width ? `w_${width}` : "w_auto",
        height ? `h_${height}` : "",
        "q_auto",
        "f_auto",
        "dpr_auto",
    ]
        .filter(Boolean)
        .join(",");

    const url = `https://res.cloudinary.com/${CLOUDINARY_CLOUD_NAME}/image/upload/${transformations}/v1/${publicId}`;

    return <img src={url} alt={alt} loading="lazy" />;
}
```

## Monitoring and Analytics

### Usage Tracking

Monitor in Cloudinary dashboard:
- **Storage usage**: Total assets stored
- **Bandwidth**: Monthly delivery bandwidth
- **Transformations**: Number of on-the-fly transformations
- **Requests**: API call volume

### Cost Optimization

1. Use auto-format and auto-quality transformations
2. Implement responsive images to reduce bandwidth
3. Set up cache headers for long-term assets
4. Use eager transformations for frequently accessed assets
5. Monitor usage against plan limits

## Troubleshooting

### Upload Failures

1. Verify API credentials are correct
2. Check file size limits (free tier: 10MB per file)
3. Ensure folder permissions are set correctly
4. Verify upload preset configuration

### Delivery Issues

1. Check that asset exists in Cloudinary
2. Verify public_id is correct
3. Ensure transformation syntax is valid
4. Check CORS settings for cross-origin requests

### Performance Issues

1. Enable auto-format and auto-quality
2. Use responsive images
3. Implement lazy loading
4. Set appropriate cache headers

## Migration from Supabase Storage

For public assets, Cloudinary is preferred over Supabase Storage because:
- Better CDN performance globally
- Advanced image transformations
- Built-in optimization
- Free tier suitable for marketing assets

Keep user-uploaded documents in Supabase Storage (private bucket) for security.
