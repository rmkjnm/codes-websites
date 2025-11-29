#!/bin/bash

echo "Renaming files for Villa Iole..."

# COMMON
cd common
mv image1.jpg entrance.jpg 2>/dev/null
mv image2.jpg common2.jpg 2>/dev/null
cd ..

# HERO (copy a temp image later)
cd hero
# hero image not added yet, so no renaming now
cd ..

# ROOMS
cd rooms

# BALCONY
cd balcony
mv image3.jpg 1.jpg 2>/dev/null
mv image4.jpg 2.jpg 2>/dev/null
cd ..

# DELUXE
cd deluxe
mv image5.jpg 1.jpg 2>/dev/null
cd ..

# EXECUTIVE
cd executive
mv iamge6.jpg 1.jpg 2>/dev/null   # fixes the typo
cd ..

# SUITE
cd suite
mv image7.jpg 1.jpg 2>/dev/null
mv image8.jpg 2.jpg 2>/dev/null
mv image9.jpg 3.jpg 2>/dev/null
cd ..

cd ..

echo "Done! Clean file names applied."

