import pygame
import sys
import textwrap
import db
pygame.init()
SCREEN_WIDTH = 1400
SCREEN_HEIGHT = 750
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("CET COOPERATIVE STORE")
bg_image = pygame.image.load("category1.png").convert()
bg_image = pygame.transform.scale(bg_image, (SCREEN_WIDTH, SCREEN_HEIGHT))

cart = {}
current_user = None

WHITE = (255,255,255)
NAVY = (16,52,120)
BLUE = (20,70,160)
GREEN = (30,150,80)
RED = (200,50,50)
GREY = (170,175,185)

font_huge = pygame.font.SysFont("arial", 52, bold=True)
font_big = pygame.font.SysFont("arial", 34, bold=True)
font_mid = pygame.font.SysFont("arial", 24, bold=True)
font_small = pygame.font.SysFont("arial", 19)
font_tiny = pygame.font.SysFont("arial", 15, bold=True)

back = pygame.Rect(30,22,110,40)
cart_btn = pygame.Rect(SCREEN_WIDTH-100,20,64,50)
cart_icon = pygame.Rect(1250,20,60,50)

def money(v):
    if v == int(v):
        return "Rs. " + str(int(v))
    else:
        return "Rs. " + str(v)

def draw_badge(x,y):
    count=0
    for iid in cart:
        count=count+cart[iid]
    if count>0:
        pygame.draw.circle(screen, (220,50,50), (x,y), 11)
        if count<100:
            text=str(count)
        else:
            text="99+"
        t = font_tiny.render(text, True, WHITE)
        screen.blit(t, t.get_rect(center=(x,y)))

def sync_cart():
    if len(cart)==0:
        return {}, ""
    rows=db.get_items_by_ids(list(cart))
    info={}
    for row in rows:
        info[row["id"]]=row
    notice=""
    for iid in list(cart):
        if iid not in info:
            del cart[iid]
            notice="Some items were updated because stock changed."
        elif info[iid]["qty"]<=0:
            del cart[iid]
            notice="Some items were updated because stock changed."
        elif cart[iid]>info[iid]["qty"]:
            cart[iid]=info[iid]["qty"]
            notice="Some items were updated because stock changed."
    return info, notice

def message(title,lines,colour,bigtext=""):
    wrapped=[]
    for line in lines:
        pieces=textwrap.wrap(line,70)
        if len(pieces)==0:
            wrapped.append("")
        for piece in pieces:
            wrapped.append(piece)
    height=195+28*len(wrapped)
    if bigtext!="":
        height=height+70
    card = pygame.Rect(0,0,760,height)
    card.center = (SCREEN_WIDTH//2, SCREEN_HEIGHT//2)
    ok = pygame.Rect(SCREEN_WIDTH//2-90, card.bottom-80, 180, 52)
    clock = pygame.time.Clock()
    run=True
    while run:
        a,b = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN or event.key == pygame.K_ESCAPE:
                    run=False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and ok.collidepoint(event.pos):
                    run=False
        screen.fill((247,250,254))
        pygame.draw.rect(screen, WHITE, card, border_radius=16)
        pygame.draw.rect(screen, colour, card, 3, border_radius=16)
        t = font_big.render(title, True, colour)
        screen.blit(t, t.get_rect(center=(card.centerx, card.y+50)))
        y = card.y+95
        if bigtext!="":
            t = font_huge.render(bigtext, True, NAVY)
            screen.blit(t, t.get_rect(center=(card.centerx, y+25)))
            y=y+70
        for line in wrapped:
            t = font_small.render(line, True, (60,70,90))
            screen.blit(t, t.get_rect(center=(card.centerx, y+10)))
            y=y+28
        if ok.collidepoint(a,b):
            pygame.draw.rect(screen, (30,100,210), ok, border_radius=10)
        else:
            pygame.draw.rect(screen, BLUE, ok, border_radius=10)
        t = font_mid.render("OK", True, WHITE)
        screen.blit(t, t.get_rect(center=ok.center))
        pygame.display.flip()
        clock.tick(60)

def cart_page():
    ROW_H=100
    TOP=100
    FOOT_H=100
    view_h=SCREEN_HEIGHT-TOP-FOOT_H
    try:
        info,notice=sync_cart()
    except db.DBError as err:
        message("Could not load your cart",[str(err)],RED)
        return False
    scroll=0
    place_btn = pygame.Rect(SCREEN_WIDTH-300, SCREEN_HEIGHT-FOOT_H+22, 240, 56)
    clock = pygame.time.Clock()
    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
    run=True
    while run:
        a,b = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
            if event.type == pygame.MOUSEWHEEL:
                scroll=scroll-event.y*40
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if back.collidepoint(event.pos):
                    return False
                if event.pos[1]>TOP and event.pos[1]<SCREEN_HEIGHT-FOOT_H:
                    ids=list(cart)
                    for k in range(len(ids)):
                        iid=ids[k]
                        y=TOP+k*ROW_H-scroll
                        minus = pygame.Rect(700,y+22,44,44)
                        plus = pygame.Rect(836,y+22,44,44)
                        remove = pygame.Rect(1170,y+22,140,44)
                        if minus.collidepoint(event.pos):
                            cart[iid]=cart[iid]-1
                            if cart[iid]<=0:
                                del cart[iid]
                            break
                        elif plus.collidepoint(event.pos):
                            if cart[iid]<info[iid]["qty"]:
                                cart[iid]=cart[iid]+1
                            break
                        elif remove.collidepoint(event.pos):
                            del cart[iid]
                            break
                if len(cart)>0 and place_btn.collidepoint(event.pos):
                    ordertotal=0
                    for iid in cart:
                        ordertotal=ordertotal+info[iid]["price"]*cart[iid]
                    try:
                        order_id=db.place_order(cart,current_user)
                    except db.OutOfStock as err:
                        lines=err.problems+["","Your cart has been adjusted."]
                        message("Some items are unavailable",lines,RED)
                        try:
                            info,notice=sync_cart()
                        except db.DBError:
                            pass
                        break
                    except db.DBError as err:
                        message("Order could not be placed",[str(err)],RED)
                        break
                    cart.clear()
                    message("Order placed!",["Order total: "+money(ordertotal),"Thank you for shopping at the CET Cooperative Store."],GREEN,"Order ID: #"+str(order_id))
                    return True

        ids=list(cart)
        max_scroll=len(ids)*ROW_H-view_h
        if max_scroll<0:
            max_scroll=0
        if scroll>max_scroll:
            scroll=max_scroll
        if scroll<0:
            scroll=0
        total=0
        for iid in ids:
            total=total+info[iid]["price"]*cart[iid]

        screen.fill((247,250,254))
        if len(ids)==0:
            t = font_big.render("Your cart is empty", True, NAVY)
            screen.blit(t, t.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2-30)))
            t = font_small.render("Add items from a category and they will show up here.", True, (90,100,120))
            screen.blit(t, t.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2+15)))
        screen.set_clip(pygame.Rect(0, TOP, SCREEN_WIDTH, view_h))
        for k in range(len(ids)):
            iid=ids[k]
            y=TOP+k*ROW_H-scroll
            minus = pygame.Rect(700,y+22,44,44)
            plus = pygame.Rect(836,y+22,44,44)
            remove = pygame.Rect(1170,y+22,140,44)
            pygame.draw.rect(screen, WHITE, (60,y,SCREEN_WIDTH-120,ROW_H-12), border_radius=12)
            pygame.draw.rect(screen, (200,215,240), (60,y,SCREEN_WIDTH-120,ROW_H-12), 2, border_radius=12)
            screen.blit(font_mid.render(info[iid]["name"], True, NAVY), (85,y+14))
            note=money(info[iid]["price"])+" each  |  "+str(info[iid]["qty"])+" in stock"
            screen.blit(font_small.render(note, True, (90,100,120)), (85,y+50))
            if minus.collidepoint(a,b):
                pygame.draw.rect(screen, (30,100,210), minus, border_radius=8)
            else:
                pygame.draw.rect(screen, BLUE, minus, border_radius=8)
            t = font_big.render("-", True, WHITE)
            screen.blit(t, t.get_rect(center=minus.center))
            if cart[iid]>=info[iid]["qty"]:
                pygame.draw.rect(screen, GREY, plus, border_radius=8)
            elif plus.collidepoint(a,b):
                pygame.draw.rect(screen, (30,100,210), plus, border_radius=8)
            else:
                pygame.draw.rect(screen, BLUE, plus, border_radius=8)
            t = font_big.render("+", True, WHITE)
            screen.blit(t, t.get_rect(center=plus.center))
            t = font_mid.render(str(cart[iid]), True, NAVY)
            screen.blit(t, t.get_rect(center=((minus.right+plus.left)//2, minus.centery)))
            screen.blit(font_mid.render(money(info[iid]["price"]*cart[iid]), True, NAVY), (930,y+30))
            if remove.collidepoint(a,b):
                pygame.draw.rect(screen, (225,80,80), remove, border_radius=8)
            else:
                pygame.draw.rect(screen, RED, remove, border_radius=8)
            t = font_small.render("Remove", True, WHITE)
            screen.blit(t, t.get_rect(center=remove.center))
        screen.set_clip(None)

        pygame.draw.rect(screen, WHITE, (0,SCREEN_HEIGHT-FOOT_H,SCREEN_WIDTH,FOOT_H))
        pygame.draw.line(screen, (200,215,240), (0,SCREEN_HEIGHT-FOOT_H), (SCREEN_WIDTH,SCREEN_HEIGHT-FOOT_H), 2)
        screen.blit(font_big.render("Total: "+money(total), True, NAVY), (60,SCREEN_HEIGHT-FOOT_H+16))
        if notice!="":
            screen.blit(font_tiny.render(notice, True, (210,120,20)), (60,SCREEN_HEIGHT-FOOT_H+66))
        if len(cart)==0:
            pygame.draw.rect(screen, GREY, place_btn, border_radius=12)
        elif place_btn.collidepoint(a,b):
            pygame.draw.rect(screen, (40,170,95), place_btn, border_radius=12)
        else:
            pygame.draw.rect(screen, GREEN, place_btn, border_radius=12)
        t = font_mid.render("Place Order", True, WHITE)
        screen.blit(t, t.get_rect(center=place_btn.center))

        pygame.draw.rect(screen, BLUE, (0,0,SCREEN_WIDTH,90))
        if back.collidepoint(a,b):
            pygame.draw.rect(screen, (50,110,200), back, border_radius=8)
        else:
            pygame.draw.rect(screen, (30,90,180), back, border_radius=8)
        screen.blit(font_small.render("< Back", True, WHITE), (back.x+24,back.y+9))
        t = font_big.render("Your Cart", True, WHITE)
        screen.blit(t, t.get_rect(center=(SCREEN_WIDTH//2,45)))
        pygame.display.flip()
        clock.tick(60)

def listing(category):
    try:
        items=db.get_items(category)
    except db.DBError as err:
        message("Could not load items",[str(err)],RED)
        return
    ROW_H=100
    TOP=100
    scroll=0
    clock = pygame.time.Clock()
    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
    run=True
    while run:
        a,b = pygame.mouse.get_pos()
        buy=[]
        for i in range(len(items)):
            buy.append(pygame.Rect(SCREEN_WIDTH-280, TOP+i*ROW_H-scroll+28, 170, 44))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return
            if event.type == pygame.MOUSEWHEEL:
                scroll=scroll-event.y*40
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if back.collidepoint(event.pos):
                    return
                elif cart_btn.collidepoint(event.pos):
                    placed=cart_page()
                    if placed:
                        return
                    try:
                        items=db.get_items(category)
                    except db.DBError as err:
                        message("Could not refresh items",[str(err)],RED)
                    break
                else:
                    for i in range(len(items)):
                        if buy[i].collidepoint(event.pos) and event.pos[1]>TOP and items[i]["qty"]>0:
                            iid=items[i]["id"]
                            if iid in cart:
                                del cart[iid]
                            else:
                                cart[iid]=1
                            break

        max_scroll=len(items)*ROW_H-(SCREEN_HEIGHT-TOP-20)
        if max_scroll<0:
            max_scroll=0
        if scroll>max_scroll:
            scroll=max_scroll
        if scroll<0:
            scroll=0

        screen.fill((247,250,254))
        screen.set_clip(pygame.Rect(0, TOP, SCREEN_WIDTH, SCREEN_HEIGHT-TOP))
        for i in range(len(items)):
            y=TOP+i*ROW_H-scroll
            out=items[i]["qty"]<=0
            if out:
                pygame.draw.rect(screen, (240,242,246), (60,y,SCREEN_WIDTH-120,ROW_H-12), border_radius=12)
                name_colour=(150,155,165)
                note_colour=(150,155,165)
            else:
                pygame.draw.rect(screen, WHITE, (60,y,SCREEN_WIDTH-120,ROW_H-12), border_radius=12)
                name_colour=NAVY
                note_colour=(90,100,120)
            pygame.draw.rect(screen, (200,215,240), (60,y,SCREEN_WIDTH-120,ROW_H-12), 2, border_radius=12)
            screen.blit(font_mid.render(items[i]["name"], True, name_colour), (85,y+14))
            screen.blit(font_small.render(items[i]["note"], True, note_colour), (85,y+50))
            screen.blit(font_mid.render(money(items[i]["price"]), True, name_colour), (SCREEN_WIDTH-420,y+22))
            if out:
                stock_text="Out of Stock"
                stock_colour=RED
            elif items[i]["qty"]<=5:
                stock_text="Only "+str(items[i]["qty"])+" left"
                stock_colour=(210,120,20)
            else:
                stock_text="In stock: "+str(items[i]["qty"])
                stock_colour=GREEN
            screen.blit(font_tiny.render(stock_text, True, stock_colour), (SCREEN_WIDTH-420,y+58))

            hot=buy[i].collidepoint(a,b) and b>TOP and not out
            if out:
                colour=GREY
                text="Out of Stock"
            elif items[i]["id"] in cart:
                if hot:
                    colour=(200,60,60)
                    text="Remove"
                else:
                    colour=GREEN
                    text="Added"
            else:
                if hot:
                    colour=(30,100,210)
                else:
                    colour=BLUE
                text="Add to Cart"
            if hot:
                pygame.draw.rect(screen, colour, buy[i].inflate(6,6), border_radius=10)
            else:
                pygame.draw.rect(screen, colour, buy[i], border_radius=10)
            label = font_mid.render(text, True, WHITE)
            screen.blit(label, label.get_rect(center=buy[i].center))
        screen.set_clip(None)

        pygame.draw.rect(screen, BLUE, (0,0,SCREEN_WIDTH,90))
        if back.collidepoint(a,b):
            pygame.draw.rect(screen, (50,110,200), back, border_radius=8)
        else:
            pygame.draw.rect(screen, (30,90,180), back, border_radius=8)
        screen.blit(font_small.render("< Back", True, WHITE), (back.x+24,back.y+9))
        t = font_big.render(category, True, WHITE)
        screen.blit(t, t.get_rect(center=(SCREEN_WIDTH//2,45)))
        if cart_btn.collidepoint(a,b):
            pygame.draw.rect(screen, (50,110,200), cart_btn, border_radius=10)
        x=cart_btn.x+12
        y=cart_btn.y+9
        points=[(x,y+3),(x+8,y+3),(x+14,y+20),(x+34,y+20),(x+40,y+7),(x+10,y+7)]
        pygame.draw.lines(screen, WHITE, False, points, 3)
        pygame.draw.circle(screen, WHITE, (x+16,y+28), 4)
        pygame.draw.circle(screen, WHITE, (x+32,y+28), 4)
        draw_badge(cart_btn.right-8, cart_btn.y+6)
        pygame.display.flip()
        clock.tick(60)

def category():
    books = pygame.Rect(264,168,254,160)
    stationery = pygame.Rect(541,168,257,160)
    calculators = pygame.Rect(821,168,261,160)
    notebooks = pygame.Rect(1105,168,265,160)
    misc = pygame.Rect(265,353,260,155)
    run=True
    while run:
        screen.blit(bg_image, (0, 0))
        a,b = pygame.mouse.get_pos()
        over=None
        name=""
        if books.collidepoint(a,b):
            over=books
            name="Books"
        elif stationery.collidepoint(a,b):
            over=stationery
            name="Stationery"
        elif calculators.collidepoint(a,b):
            over=calculators
            name="Calculators"
        elif notebooks.collidepoint(a,b):
            over=notebooks
            name="Notebooks"
        elif misc.collidepoint(a,b):
            over=misc
            name="Miscellaneous"
        if name!="" or cart_icon.collidepoint(a,b):
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)
        else:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)
        if name!="":
            glow = pygame.Surface(over.size, pygame.SRCALPHA)
            pygame.draw.rect(glow, (20,90,200,45), glow.get_rect(), border_radius=14)
            pygame.draw.rect(glow, (20,90,200,255), glow.get_rect(), 3, border_radius=14)
            screen.blit(glow, over)
        draw_badge(1298,31)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run=False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if name!="":
                    listing(name)
                elif cart_icon.collidepoint(event.pos):
                    cart_page()
                break
        pygame.display.flip()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    category()
