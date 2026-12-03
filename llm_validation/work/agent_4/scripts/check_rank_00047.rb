# stdlib-only: does redefining Kernel's singleton `require` intercept a bare `require`?
class << Kernel
  def require(n); true; end
end
begin
  require 'nonexistent_gem_zzz'
  puts "intercepted"
rescue LoadError => e
  puts "bare require NOT intercepted: #{e.class}"
end
