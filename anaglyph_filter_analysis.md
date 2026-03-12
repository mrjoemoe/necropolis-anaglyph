# Anaglyph Filter Analysis of Provided Pixel Map

## Overview

The image is composed of dense RGB pixel noise using combinations of:

Primary components: - Red (R) - Green (G) - Blue (B)

Secondary mixes: - Yellow (R+G) - Cyan (G+B) - Magenta / Purple (R+B)

Tertiary / variations: - Orange (R dominant + some G) - Pink (R
dominant + some B) - White (R+G+B full intensity) - Dark variants
(reduced intensity values) - Light variants (high intensity values)

Because the image is RGB additive color space, every pixel is some
numeric combination of: R (0--255), G (0--255), B (0--255)

Color filters function by **transmitting their own wavelength band and
attenuating others**.

------------------------------------------------------------------------

# RED FILTER (passes R, blocks G and B)

## Bucket 1 --- Pass Mostly Unaffected

These pixels already contain strong Red channel values.

-   Pure Red (255,0,0)
-   Orange (high R, medium G)
-   Pink (high R, some B)
-   Magenta / Purple (R+B)
-   White (contains R)

These retain brightness proportional to their red channel.

## Bucket 2 --- Take On Red Tone

These contain some red but also significant green/blue which gets
suppressed.

-   Yellow (R+G → G suppressed → appears darker red)
-   Light Yellow
-   Light Green (if small red present → becomes muddy red)
-   White (becomes red-tinted because G and B reduced)

These collapse toward the red component.

## Bucket 3 --- Go Dark

Little to no red channel.

-   Green (0,255,0)
-   Blue (0,0,255)
-   Cyan (G+B)
-   Dark Green
-   Dark Blue

Since R≈0, they appear dark through the red filter.

------------------------------------------------------------------------

# GREEN FILTER (passes G, blocks R and B)

## Bucket 1 --- Pass Mostly Unaffected

-   Pure Green
-   Light Green
-   Dark Green
-   Yellow (strong G present)
-   Cyan (strong G present)
-   White (contains G)

These remain visible proportional to G channel.

## Bucket 2 --- Take On Green Tone

-   Yellow (R+G → R suppressed → greener)
-   Cyan (G+B → B suppressed → greener)
-   White (becomes green-tinted)
-   Orange (R dominant → muted greenish tone)

## Bucket 3 --- Go Dark

-   Red
-   Blue
-   Magenta / Purple
-   Dark Red
-   Dark Blue

Minimal green channel → dark appearance.

------------------------------------------------------------------------

# BLUE FILTER (passes B, blocks R and G)

## Bucket 1 --- Pass Mostly Unaffected

-   Pure Blue
-   Dark Blue
-   Cyan (contains B)
-   Magenta / Purple (contains B)
-   White (contains B)

## Bucket 2 --- Take On Blue Tone

-   Purple (R+B → R suppressed → bluer)
-   Cyan (G+B → G suppressed → bluer)
-   White (becomes blue-tinted)
-   Pink (R dominant + B → R suppressed → bluish gray)

## Bucket 3 --- Go Dark

-   Red
-   Green
-   Yellow
-   Orange
-   Dark Green
-   Dark Red

Minimal blue channel → dark appearance.

------------------------------------------------------------------------

# Why This Matters for Your Image

Your image is high-frequency RGB noise. That means:

-   Each pixel contains random mixtures of R, G, and B.
-   When viewed through a filter, the image collapses into a
    **single-channel intensity map**.
-   Any hidden message encoded primarily in one channel will emerge when
    the other two are attenuated.
-   Blue is especially useful in red/green anaglyph designs because red
    and green filters treat it as mostly dark.

In effect:

A filter reduces the 3D RGB space to a 1D scalar defined by its channel
component.

Red filter → brightness ≈ R value\
Green filter → brightness ≈ G value\
Blue filter → brightness ≈ B value

That is the mechanical reason pixels fall into their respective buckets.
