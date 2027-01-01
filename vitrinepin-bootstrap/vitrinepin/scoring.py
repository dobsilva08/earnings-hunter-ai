def score_product(item:dict)->int:
 score=30
 if item.get('thumbnail'): score+=20
 if item.get('price') is not None: score+=15
 if item.get('permalink'): score+=15
 if item.get('sold_quantity',0): score+=10
 if item.get('category_id'): score+=10
 return min(score,100)
