var ctx = document.querySelector("canvas").getContext("2d"),
    inp = document.querySelector("input"),
    w = ctx.canvas.width,
    h = ctx.canvas.height,
    filterFill = [],
    filler = [];                                     // global ball array

  ctx.fillStyle = "rgb(0, 0, 0)";                     // fill must be a solid color
  generate(inp.value)                                 // init default text
  inp.onkeyup = function () { generate(inp.value) };    // get some text to demo
  function getRandomIntInclusive(min, max) {
    const minCeiled = Math.ceil(min);
    const maxFloored = Math.floor(max);
    return Math.floor(Math.random() * (maxFloored - minCeiled + 1) + minCeiled); // The maximum is inclusive and the minimum is inclusive
  }

  function generate(txt) {
    var i, radius = 1,                                // ball radius
      data32;                                       // we'll use uint32 for speed
    filterFill = [];
    filler = [];                                       // clear ball array
    ctx.clearRect(0, 0, w, h);                        // clear canvas so we can
    ctx.font = "24px Tahoma";                          // set font
    ctx.fillText(txt.toUpperCase(), 0, 25);           // draw the text (default 10px)

    // get a Uint32 representation of the bitmap:
    data32 = new Uint32Array(ctx.getImageData(0, 0, w, h).data.buffer);

    // loop through each pixel. We will only store the ones with alpha = 255
    for (i = 0; i < data32.length; i++) {
      if (data32[i] & 0xff000000) {             // check alpha mask
        filler.push({                            // add new ball if a solid pixel
          x: (i % w) * radius * 2 + radius,     // use position and radius to
          y: ((i / w) | 0) * radius * 2 + radius, // pre-calc final position and size
          radius: radius,
          a: (Math.random() * 250) | 0            // just to demo animation capability
        });
      } else {
        filterFill.push({                            // add new ball if a solid pixel
          x: (i % w) * radius * 2 + radius,     // use position and radius to
          y: ((i / w) | 0) * radius * 2 + radius, // pre-calc final position and size
          radius: radius,
          a: (Math.random() * 250) | 0            // just to demo animation capability
        });
      }
    }
    // return array - here we'll animate it directly to show the resulting objects:
    ctx.clearRect(0, 0, w, h);
    ctx.beginPath();
    for (var i = 0, ball; ball = filler[i]; i++) {
      //generate rands for fill pixels
    let GFill = getRandomIntInclusive(50, 255);
    let RFill = 110;
    let BFill = getRandomIntInclusive(50,255);
    ctx.fillStyle = "rgb("+RFill+", "+GFill+", "+BFill+")";               // fill must be a solid color
      var dx = ball.radius,   // do something funky
        dy = ball.radius;
      //ctx.moveTo(ball.x + dx, ball.y + dy);
      ctx.fillRect(ball.x-2 + dx, ball.y-2 + dy, ball.radius+2, ball.radius+2);
      ctx.closePath();
    }
    for (var i = 0, ball; ball = filterFill[i]; i++) {
          //generate rands for space
    let GNegative = getRandomIntInclusive(50, 255);
    let RNegative = 0;
    let BNegative = getRandomIntInclusive(50,255);
    ctx.fillStyle = "rgb("+RNegative+", "+GNegative+", "+BNegative+")";                // fill must be a solid color

      var dx = ball.radius,   // do something funky
        dy = ball.radius;
      //ctx.moveTo(ball.x + dx, ball.y + dy);
      ctx.fillRect(ball.x-2 + dx, ball.y-2 + dy, ball.radius+2, ball.radius+2);
      ctx.closePath();
    }
    ctx.fill();
    //requestAnimationFrame(animate);
  };