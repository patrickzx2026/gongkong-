def slots(im):
 return [sum(im.getpixel((x,y))==(0,255,0) for x in range(232,237) for y in range(a,a+33)) for a in (70,186)]
