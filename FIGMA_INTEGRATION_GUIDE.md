# Figma Design Integration Guide

This guide explains how to integrate your Figma design into the retail AI system frontend.

## 🎨 Current Frontend Structure

The system uses a modular frontend structure that's easy to customize:

```
frontend/
├── index.html      # Main HTML structure
├── styles.css      # All CSS styling
└── app.js          # JavaScript functionality
```

## 🔄 How to Apply Your Figma Design

### Step 1: Extract Figma Design Elements

From your Figma design, extract:
- **Colors**: Primary, secondary, accent colors
- **Typography**: Font families, sizes, weights
- **Layout**: Grid systems, spacing, component sizes
- **Components**: Buttons, cards, navigation, forms
- **Icons**: Custom icons or icon sets used

### Step 2: Update CSS Variables

Replace the CSS variables in `frontend/styles.css`:

```css
:root {
    /* Update these with your Figma colors */
    --primary-color: #your-primary-color;
    --secondary-color: #your-secondary-color;
    --success-color: #your-success-color;
    --danger-color: #your-danger-color;
    --warning-color: #your-warning-color;
    --background-color: #your-background-color;
    --surface-color: #your-surface-color;
    --text-primary: #your-text-color;
    --text-secondary: #your-secondary-text;
    
    /* Update fonts */
    --font-family: 'YourFontFamily', sans-serif;
    --font-size-base: 16px;
    
    /* Update spacing and borders */
    --border-radius: 8px; /* Your preferred border radius */
    --shadow: your-box-shadow-definition;
}
```

### Step 3: Component Styling

The system has these main UI components that you can restyle:

#### Navigation Header
```css
.header {
    /* Apply your header design */
}

.nav-item {
    /* Style navigation items */
}
```

#### Dashboard Cards
```css
.card {
    /* Apply your card design */
}

.stat-card {
    /* Style dashboard statistics cards */
}
```

#### Camera Zones
```css
.camera-feed {
    /* Style camera feed containers */
}

.zone-tab {
    /* Style zone switching tabs */
}
```

#### Forms and Buttons
```css
.btn {
    /* Apply your button styles */
}

.form-group {
    /* Style form inputs */
}
```

### Step 4: Layout Customization

The system uses CSS Grid and Flexbox for layouts. Key layout classes:

```css
.stats-grid {
    /* Dashboard statistics grid */
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
}

.camera-grid {
    /* Camera layout grid */
}

.dashboard-grid {
    /* Main dashboard layout */
}
```

### Step 5: Add Custom Components

If your Figma design has unique components, add them:

1. **Add HTML structure** in `index.html`
2. **Add CSS styling** in `styles.css`
3. **Add JavaScript functionality** in `app.js`

## 🎯 Specific Integration Areas

### Zone-Based Interface

Your design should account for three main zones:

1. **Entrance Zone**: Single camera view with registration form
2. **Shopping Zone**: Multi-camera grid (2x2 or 4x1 layout)
3. **Billing Zone**: Split-screen with two cameras

### Real-time Data Display

The system displays real-time data in these areas:
- Customer count
- Active cameras
- Sales amounts
- Activity feed
- Zone status

### Camera Feed Integration

Camera feeds are displayed as `<img>` elements that update every 500ms:

```html
<img id="entranceCameraFeed" src="..." alt="Camera Feed">
```

Style these with your design requirements.

## 🖼️ Asset Integration

### Custom Icons

Replace Font Awesome icons with your custom icons:

```html
<!-- Current -->
<i class="fas fa-store"></i>

<!-- Your custom -->
<img src="assets/your-store-icon.svg" alt="Store">
```

### Custom Fonts

Add your custom fonts:

```html
<link href="https://fonts.googleapis.com/css2?family=YourFont:wght@300;400;500;600;700&display=swap" rel="stylesheet">
```

### Images and Logos

Add your branding:

```html
<div class="logo">
    <img src="assets/your-logo.png" alt="Your Brand">
    <span>Your Store Name</span>
</div>
```

## 📱 Responsive Design

Ensure your Figma design works on different screen sizes:

```css
/* Mobile */
@media (max-width: 768px) {
    .camera-grid {
        grid-template-columns: 1fr;
    }
}

/* Tablet */
@media (max-width: 1024px) {
    .stats-grid {
        grid-template-columns: repeat(2, 1fr);
    }
}
```

## 🎨 Color Scheme Integration

### Dark Mode Support

If your Figma design includes dark mode:

```css
[data-theme="dark"] {
    --background-color: #1a1a1a;
    --surface-color: #2d2d2d;
    --text-primary: #ffffff;
}
```

### Brand Colors

Map your brand colors to system functions:

```css
:root {
    --entrance-color: #your-entrance-zone-color;
    --shopping-color: #your-shopping-zone-color;
    --billing-color: #your-billing-zone-color;
}
```

## 🔧 Implementation Steps

### Quick Start Integration

1. **Copy your Figma CSS exports** to `styles.css`
2. **Update HTML structure** in `index.html` if needed
3. **Test the integration** by running the system
4. **Adjust responsive behavior** for different screen sizes
5. **Integrate custom JavaScript** if your design requires it

### Advanced Integration

1. **Component-by-component replacement**:
   - Start with header/navigation
   - Update dashboard cards
   - Redesign camera feeds
   - Style forms and modals

2. **Animation and interactions**:
   - Add CSS transitions
   - Include hover effects
   - Implement loading states

3. **Custom JavaScript features**:
   - Add design-specific interactions
   - Implement custom animations
   - Create unique UI behaviors

## 📋 Testing Your Integration

1. **Visual Testing**: Compare with Figma design
2. **Responsive Testing**: Check on different screen sizes
3. **Functionality Testing**: Ensure all features still work
4. **Performance Testing**: Check loading times
5. **Cross-browser Testing**: Test on different browsers

## 🚀 Deployment with Custom Design

After integrating your design:

1. Test the complete system:
   ```bash
   python start_complete_system.py
   ```

2. Verify all features work with your design
3. Check responsive behavior
4. Ensure camera feeds display properly
5. Test all user interactions

## 💡 Tips for Best Results

1. **Keep the existing HTML structure** and just update CSS
2. **Use CSS custom properties** for easy theme switching
3. **Test frequently** while making changes
4. **Maintain accessibility** (contrast ratios, font sizes)
5. **Optimize for performance** (minimize CSS, compress images)

## 🆘 Common Issues

### Camera Feeds Not Displaying
- Check if your CSS hasn't hidden the camera containers
- Ensure image elements have proper dimensions

### Layout Breaking
- Verify grid and flexbox properties
- Check for CSS conflicts with existing classes

### JavaScript Errors
- Ensure you haven't removed required HTML elements
- Check browser console for errors

---

**Need Help?** 
If you share your specific Figma design elements (colors, fonts, layout preferences), I can provide more targeted integration code!